import logging as log
import re
import tempfile
import time
import unicodedata
import zipfile
from pathlib import Path

import requests
from pypinyin import lazy_pinyin, load_phrases_dict
from tqdm import tqdm

# pypinyin 字级默认读音与常用词不符的词
load_phrases_dict(
    {
        "大黄蜂": [["dà"], ["huáng"], ["fēng"]],
        "长爪": [["cháng"], ["zhǎo"]],
        "长针": [["cháng"], ["zhēn"]],
        "风蚀长阶": [["fēng"], ["shí"], ["cháng"], ["jiē"]],
    }
)


def download_to(
    url: str,
    to: Path,
    headers: dict[str, str] | None = None,
    retries: int = 5,
):
    """
    下载并缓存，如果读取到则跳过下载。遇到 429 等临时错误会重试
    """
    if to.exists():
        log.info(f"文件已存在：{to}，跳过下载。")
        return to

    # 下载文件
    log.info("开始下载文件...")
    for attempt in range(retries):
        try:
            response = requests.get(url, stream=True, headers=headers, timeout=60)
            response.raise_for_status()
            break
        except (requests.HTTPError, requests.ConnectionError, requests.Timeout) as e:
            if isinstance(e, requests.HTTPError) and e.response is not None:
                e.response.close()
                status = e.response.status_code
            else:
                status = None
            if attempt == retries - 1 or (
                status is not None and status not in (429, 500, 502, 503, 504)
            ):
                raise
            log.warning(f"请求失败（{status or type(e).__name__}），{attempt + 1} 秒后重试。")
            time.sleep(attempt + 1)
    with response:
        total_size = int(response.headers.get("content-length", 0))
        with (
            open(to, "wb") as file,
            tqdm(
                desc="下载进度",
                total=total_size,
                unit="B",
                unit_scale=True,
                unit_divisor=1024,
            ) as bar,
        ):
            for chunk in response.iter_content(chunk_size=1024):
                file.write(chunk)
                bar.update(len(chunk))
    log.info(f"文件下载完成，保存到 {to}。")
    return to


def extract(zip_path: Path):
    assert zip_path.exists(), "文件不存在：{}".format(zip_path)

    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    log.info(f"创建临时目录：{temp_dir}")
    # 解压文件
    log.info("开始解压文件...")
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(temp_dir)
    files = list(Path(temp_dir).glob("*"))
    if len(files) == 1 and files[0].is_dir():
        to = files[0]
    else:
        to = Path(temp_dir)
    log.info(f"文件解压完成，解压后主路径：{to}")

    return to


def contains_chinese(text):
    """
    判断字符串内是否包含中文
    """
    # 使用正则表达式匹配汉字
    pattern = re.compile(r"[\u4e00-\u9fff]")
    match = pattern.search(text)
    return bool(match)


def all_are_chinese(text: str) -> bool:
    """
    判断字符串是否完全由中文组成
    """
    for char in text:
        if not "\u4e00" <= char <= "\u9fff":
            return False
    return True


def keep_ascii(s):
    """
    去除字符串中的非 ASCII 字符
    """
    return "".join(c for c in unicodedata.normalize("NFKD", s) if ord(c) < 128)


def to_pinyin(term: str) -> str:
    """
    汉字转写为无声调拼音，ü 按普通字母处理
    """
    syllables = []
    for syllable in lazy_pinyin(term):
        ascii_letters = "".join(
            c
            for c in unicodedata.normalize("NFKD", syllable)
            if c.isascii() and c.isalpha()
        )
        if ascii_letters:
            syllables.append(ascii_letters)
    return " ".join(syllables)
