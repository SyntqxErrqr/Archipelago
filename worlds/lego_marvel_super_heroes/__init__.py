from worlds.LauncherComponents import Component, Type, components, launch

from .world import LMSHWorld as LMSHWorld


def launch_client(*args: str) -> None:
    from .client import launch as launch_lmsh_client
    launch(launch_lmsh_client, name="LEGO Marvel Super Heroes Client", args=args)


components.append(Component("LEGO Marvel Super Heroes Client", func=launch_client,
                            component_type=Type.CLIENT, supports_uri=True, game_name="LEGO Marvel Super Heroes"))
