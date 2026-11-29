"""
LEGO Marvel Super Heroes client: attaches to the running game (LEGOMARVEL.exe) and talks to the Archipelago server.

What it does so far:
- Sends checks for completed levels, True Believer, Stan Lee, minikits (by count) and character unlocks, read from
  the game's area records, and the goal once Galactus is beaten. A level's checks wait until its Unlock has been
  received (the story is linear, so levels can't be opened out of order); see checks.py.
- Studs items are added to the game's stud wallet.
- Every shuffled character is kept locked until its item arrives (and unlocked once it has), including characters
  the story would unlock on its own. Starting characters are unlocked.
- Shuffled Red Bricks are bought for you when their item arrives (switch them on in the pause screen's Extras) and
  kept unbought until then. Finding a bonus level's Red Brick sends that level's Red Brick check.
- With token checks on, collecting a Character Token sends its check. Token characters are given and taken through
  the "owned" flag only, so their "available" bit keeps meaning "token collected" (see checks.collected_tokens). The
  game hides the tokens of characters you own, so receiving a token character also sends its token check.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from typing import Any

import Utils
from CommonClient import ClientCommandProcessor, CommonContext, get_base_parser, gui_enabled, server_loop
from NetUtils import ClientStatus, NetworkItem

from ..data import (
    CHARACTER_BY_INDEX,
    GAME_NAME,
    ITEM_ID_CHARACTER_BASE,
    ITEM_ID_STUDS,
    STUDS_PER_ITEM,
    TOKEN_BY_CHARACTER,
)
from .checks import (
    MAX_AREA_ID,
    MAX_TOKEN_GAME_ID,
    collected_tokens,
    completed_locations,
    entered_closed_levels,
    goal_reached,
    red_bricks_bought_mask,
)
from .game import Game, GameNotRunning, UnsupportedGameVersion, set_unlocked

logger = logging.getLogger("Client")

POLL_SECONDS = 0.5


class LMSHCommandProcessor(ClientCommandProcessor):
    ctx: LMSHContext

    def _cmd_game(self) -> None:
        """Show whether the client is attached to LEGO Marvel Super Heroes."""
        game = self.ctx.game_process
        if game is None:
            logger.info(f"Not attached to the game. {self.ctx.game_status}")
            return
        data = game.game_data()
        if data is None:
            logger.info(f"Attached to LEGOMARVEL.exe at {game.base:#x}; no save loaded.")
            return
        logger.info(f"Attached to LEGOMARVEL.exe at {game.base:#x}. Banked studs: {game.wallet(data):,}, "
                    f"this level: {game.level_studs:,}.")


class LMSHContext(CommonContext):
    game = GAME_NAME
    items_handling = 0b111  # every item, including our own and starting inventory
    command_processor = LMSHCommandProcessor

    def __init__(self, server_address: str | None, password: str | None) -> None:
        super().__init__(server_address, password)
        self.game_process: Game | None = None
        self.game_status = "Waiting for the game to start."
        self.slot_data: dict[str, Any] = {}
        self.items_applied = 0
        self.warned_unimplemented = False
        self.warned_unknown_ids = False
        self.warned_levels: set[str] = set()

    # ---- server ----

    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def on_package(self, cmd: str, args: dict[str, Any]) -> None:
        if cmd == "Connected":
            self.slot_data = args.get("slot_data") or {}
            self.items_applied = self.load_state().get("items_applied", 0)
            if not self.warned_unimplemented:
                self.warned_unimplemented = True
                logger.warning("Story levels play in the game's usual order; a level's checks are sent once you "
                               "have received its Unlock. Red Bricks you receive are bought for you: switch them "
                               "on in the pause screen's Extras.")

    async def disconnect(self, allow_autoreconnect: bool = False) -> None:
        self.slot_data = {}
        await super().disconnect(allow_autoreconnect)

    # ---- state kept between sessions ----

    def state_path(self) -> str | None:
        seed_name = getattr(self, "server_seed_name", None) or self.seed_name
        if not seed_name or self.slot is None:
            return None
        return Utils.cache_path("lmsh_client", f"{seed_name}_{self.slot}.json")

    def load_state(self) -> dict[str, Any]:
        path = self.state_path()
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_state(self) -> None:
        path = self.state_path()
        if not path:
            return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"items_applied": self.items_applied}, f)

    # ---- game ----

    def attach(self) -> None:
        if self.game_process is not None and self.game_process.alive:
            return
        if self.game_process is not None:
            logger.info("Lost the game process.")
            self.game_process.close()
            self.game_process = None
        try:
            self.game_process = Game()
        except GameNotRunning:
            self.game_status = "Waiting for the game to start."
            return
        except UnsupportedGameVersion as e:
            self.game_status = str(e)
            return
        self.game_status = "Attached."
        logger.info("Attached to LEGO Marvel Super Heroes.")

    def apply_items(self, game: Game, data: int) -> None:
        """Give the game every one-off item (Studs) received since the last time, in order."""
        new_items: list[NetworkItem] = self.items_received[self.items_applied:]
        if not new_items:
            return
        for item in new_items:
            if item.item == ITEM_ID_STUDS:
                game.add_studs(data, int(self.slot_data.get("studs_per_item", STUDS_PER_ITEM)))
            self.items_applied += 1
        self.save_state()

    def sync_characters(self, game: Game, data: int) -> None:
        """Unlock shuffled characters we have received and lock the rest; starting characters are unlocked."""
        received = {item.item - ITEM_ID_CHARACTER_BASE for item in self.items_received}
        wanted: dict[int, bool] = {}
        for index in self.slot_data.get("starting_characters", []):
            wanted[index] = True
        for index in self.slot_data.get("shuffled_characters", []):
            wanted[index] = index in received
        characters = [(CHARACTER_BY_INDEX[index], unlocked) for index, unlocked in wanted.items()]
        known = [(c, unlocked) for c, unlocked in characters if c.game_id is not None]
        if len(known) < len(characters) and not self.warned_unknown_ids:
            self.warned_unknown_ids = True
            logger.warning("Some shuffled characters (DLC) have no known game id; they keep their usual unlock.")
        if not known:
            return
        max_id = max(c.game_id for c, _ in known)
        bits, flags = game.character_unlocks(data, max_id)
        new_bits, new_flags = bytearray(bits), bytearray(flags)
        tokens = bool(self.slot_data.get("token_checks"))
        for character, unlocked in known:
            set_unlocked(new_bits, new_flags, character.game_id, unlocked,
                         owned_only=tokens and character in TOKEN_BY_CHARACTER)
        if new_bits != bits or new_flags != flags:
            game.write_character_unlocks(data, new_bits, new_flags)

    def sync_red_bricks(self, game: Game, data: int) -> None:
        """Buy received shuffled Red Bricks and keep the rest of the shuffled ones unbought."""
        bought = game.red_bricks_bought(data)
        wanted = red_bricks_bought_mask(bought, self.slot_data, {item.item for item in self.items_received})
        if wanted != bought:
            game.write_red_bricks_bought(data, wanted)

    async def send_checks(self, game: Game, data: int) -> None:
        records = game.area_records(data, MAX_AREA_ID)
        received = {item.item for item in self.items_received}
        available_bits, _ = game.character_unlocks(data, MAX_TOKEN_GAME_ID)
        new = ((completed_locations(records, self.slot_data, received)
                | collected_tokens(available_bits, self.slot_data, received)) & self.missing_locations)
        if new:
            await self.check_locations(new)
        for level in entered_closed_levels(records, self.slot_data, received):
            if level.name not in self.warned_levels:
                self.warned_levels.add(level.name)
                logger.info(f"You've played {level.name} before receiving its Unlock: its checks will be sent once "
                            f"the Unlock arrives.")
        if not self.finished_game and goal_reached(records, self.slot_data, received):
            self.finished_game = True
            await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
            logger.info("Goal complete!")

    def make_gui(self):
        ui = super().make_gui()
        ui.base_title = "Archipelago LEGO Marvel Super Heroes Client"
        return ui


async def game_loop(ctx: LMSHContext) -> None:
    while not ctx.exit_event.is_set():
        try:
            ctx.attach()
            game = ctx.game_process
            if game is not None and ctx.slot is not None and ctx.slot_data:
                data = game.game_data()
                if data is not None:
                    ctx.apply_items(game, data)
                    ctx.sync_characters(game, data)
                    ctx.sync_red_bricks(game, data)
                    await ctx.send_checks(game, data)
        except Exception:  # noqa: BLE001 - keep the loop alive; the game may close at any moment
            logger.exception("Error talking to the game")
            if ctx.game_process is not None:
                ctx.game_process.close()
                ctx.game_process = None
        await asyncio.sleep(POLL_SECONDS)


def launch(*args: str) -> None:
    async def main() -> None:
        parser = get_base_parser(description="LEGO Marvel Super Heroes Archipelago client")
        parser.add_argument("--name", default=None, help="Slot name to connect as.")
        parser.add_argument("url", nargs="?", help="Archipelago connection url")
        parsed = parser.parse_args(args)
        if parsed.url:
            from CommonClient import handle_url_arg
            parsed = handle_url_arg(parsed, parser=parser)
        ctx = LMSHContext(parsed.connect, parsed.password)
        ctx.auth = parsed.name
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
        game_task = asyncio.create_task(game_loop(ctx), name="game loop")
        if gui_enabled:
            ctx.run_gui()
        ctx.run_cli()
        await ctx.exit_event.wait()
        await ctx.shutdown()
        game_task.cancel()

    Utils.init_logging("LMSHClient", exception_logger="Client")
    import colorama
    colorama.just_fix_windows_console()
    asyncio.run(main())
    colorama.deinit()
