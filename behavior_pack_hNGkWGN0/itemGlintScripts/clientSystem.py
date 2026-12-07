# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi


POST_PROCESS_NAME = "itemglint_held_outline"


class ItemGlintClientSystem(clientApi.GetClientSystemCls()):

    def __init__(self, namespace, system_name):
        super(ItemGlintClientSystem, self).__init__(namespace, system_name)
        self._post_process = None
        self._installed = False
        self._enabled = None
        self._ticks = 0

        self.ListenForEvent(
            clientApi.GetEngineNamespace(),
            clientApi.GetEngineSystemName(),
            "LoadClientAddonScriptsAfter",
            self,
            self._on_client_loaded
        )

    def _on_client_loaded(self, _args):
        self._install_post_process()
        self._refresh_enabled(True)

    def _install_post_process(self):
        try:
            level_id = clientApi.GetLevelId()
            self._post_process = clientApi.GetEngineCompFactory().CreatePostProcess(level_id)

            process = {
                "name": POST_PROCESS_NAME,
                "enable": False,
                "paras": [
                    {"name": "primary_red", "value": 0.10, "range": [0.0, 2.0]},
                    {"name": "primary_green", "value": 0.95, "range": [0.0, 2.0]},
                    {"name": "primary_blue", "value": 1.35, "range": [0.0, 2.0]},
                    {"name": "intensity", "value": 1.20, "range": [0.0, 3.0]},
                    {"name": "secondary_red", "value": 1.30, "range": [0.0, 2.0]},
                    {"name": "secondary_green", "value": 0.18, "range": [0.0, 2.0]},
                    {"name": "secondary_blue", "value": 0.85, "range": [0.0, 2.0]},
                    {"name": "near_depth", "value": 0.965, "range": [0.80, 1.0]}
                ],
                "pass_array": [
                    {
                        "render_target": {"width": 1.0, "height": 1.0},
                        "material": "itemglint_postprocess",
                        "depth_enable": True
                    }
                ]
            }

            added = self._post_process.AddPostProcess(process)
            order = self._post_process.GetPostProcessOrder() or []
            self._installed = bool(added or POST_PROCESS_NAME in order)
            print("[ItemGlint] post-process installed=%s added=%s order=%s" % (
                self._installed,
                added,
                POST_PROCESS_NAME in order
            ))
        except Exception as error:
            self._installed = False
            print("[ItemGlint] post-process install failed: %s" % error)

    @staticmethod
    def _contains_item(item):
        if not isinstance(item, dict):
            return False
        name = item.get("newItemName") or item.get("itemName") or item.get("name")
        count = item.get("count", 1)
        return bool(name and name != "minecraft:air" and count > 0)

    def _should_enable(self):
        player_id = clientApi.GetLocalPlayerId()
        if not player_id:
            return False

        view = clientApi.GetEngineCompFactory().CreatePlayerView(player_id)
        if view.GetPerspective() != 0:
            return False

        item = clientApi.GetEngineCompFactory().CreateItem(player_id)
        return self._contains_item(item.GetCarriedItem()) or self._contains_item(item.GetOffhandItem())

    def _refresh_enabled(self, force=False):
        if not self._installed or self._post_process is None:
            return

        try:
            enabled = self._should_enable()
            if force or enabled != self._enabled:
                result = self._post_process.SetEnableByName(POST_PROCESS_NAME, enabled)
                active = self._post_process.CheckEnabledByName(POST_PROCESS_NAME)
                self._enabled = enabled if result and active == enabled else None
                print("[ItemGlint] enabled=%s result=%s active=%s" % (
                    enabled,
                    result,
                    active
                ))
        except Exception as error:
            print("[ItemGlint] state update failed: %s" % error)

    def Update(self):
        self._ticks += 1
        if not self._installed:
            if self._ticks % 60 == 0:
                self._install_post_process()
            return

        if self._ticks % 6 == 0:
            self._refresh_enabled()

    def Destroy(self):
        if self._post_process is not None and self._installed:
            try:
                self._post_process.SetEnableByName(POST_PROCESS_NAME, False)
            except Exception:
                pass
