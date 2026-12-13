import questionary

from .arknights import NAME as arknights_NAME
from .arknights import main as arknights_main
from .cedict import NAME as cedict_NAME
from .cedict import main as cedict_main
from .galgame import NAME as galgame_NAME
from .galgame import main as galgame_main
from .mahjong import NAME as mahjong_NAME
from .mahjong import main as mahjong_main
from .silksong import NAME as silksong_NAME
from .silksong import main as silksong_main
from .zhwiki import NAME as zhwiki_NAME
from .zhwiki import main as zhwiki_main

ret = questionary.select(
    "Select the dict you want to make",
    choices=[
        cedict_NAME,
        galgame_NAME,
        zhwiki_NAME,
        arknights_NAME,
        mahjong_NAME,
        silksong_NAME,
    ],
).ask()

if ret == cedict_NAME:
    cedict_main()
elif ret == galgame_NAME:
    galgame_main()
elif ret == zhwiki_NAME:
    zhwiki_main()
elif ret == arknights_NAME:
    arknights_main()
elif ret == mahjong_NAME:
    mahjong_main()
elif ret == silksong_NAME:
    silksong_main()
