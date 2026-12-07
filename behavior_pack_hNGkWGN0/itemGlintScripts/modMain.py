# -*- coding: utf-8 -*-

from mod.common.mod import Mod
import mod.client.extraClientApi as clientApi


@Mod.Binding(name="ItemGlint", version="1.2.0")
class ItemGlintMod(object):

    @Mod.InitClient()
    def init_client(self):
        clientApi.RegisterSystem(
            "ItemGlint",
            "ItemGlintClient",
            "itemGlintScripts.clientSystem.ItemGlintClientSystem"
        )
