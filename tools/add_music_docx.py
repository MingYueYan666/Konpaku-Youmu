# -*- coding: utf-8 -*-
"""把「音乐界面」的说明和「音乐播放器原理」写进 网站页面.docx。"""
import copy
from docx import Document
from docx.oxml.ns import qn

SRC = r"D:\集合\文档\GitHub\兔子站\网站页面.docx"
doc = Document(SRC)

about_head = None
for p in doc.paragraphs:
    if p.style.name == "Heading 1" and p.text.strip() == "关于":
        about_head = p
        break
if about_head is None:
    raise SystemExit("没找到「关于」这一节")


def add_p(text="", style=None):
    p = doc.add_paragraph()
    if style:
        p.style = doc.styles[style]
    if text:
        p.add_run(text)
    return p


def P(*texts):
    p = doc.add_paragraph()
    for i, t in enumerate(texts):
        if i:
            p.add_run().add_break()
        p.add_run(t)
    return p


def H(level, text):
    return add_p(text, "Heading %d" % level)


def add_code(code):
    lines = code.strip("\n").split("\n")
    table = doc.add_table(rows=1, cols=1)
    table.style = doc.styles["Table Grid"]
    table.autofit = True
    cell = table.cell(0, 0)
    cell.paragraphs[0].add_run(lines[0])
    for line in lines[1:]:
        p = cell.add_paragraph()
        if line:
            p.add_run(line)
    add_p("")
    return table


blocks = []


def flush():
    for el in blocks:
        about_head._p.addprevious(el)
    blocks.clear()


def hold(element):
    blocks.append(element)


# 先把要写的东西都建在文末，再整体挪到「关于」前面
H(1, "音乐界面")
P("Template = 音乐界面")
H(2, "音乐")
P("这个页面就干一件事：放歌。",
  "歌不是存在站里的，是从网易云那边借来的，所以能不能放得看那边给不给面子。")
H(3, "页面上有什么")
P("上面是播放器：一张转着的唱片、封面、歌名、歌手、进度条、音量条，还有上一首、播放、下一首、随机、单曲循环这几个按钮。",
  "下面是歌单：左边一排标签切换歌单，右边是这个歌单里的歌，点一下就放。",
  "最上面还有两行提示，一行是正在加载，一行是加载失败的时候给你重试用。")
H(3, "怎么用")
P("打开页面它自己会去加载配置好的那几个歌单，不用你点。",
  "想听别的歌单，把网易云的歌单链接贴到输入框里，点提取歌单。",
  "进度条和音量条都能拖，拖动的时候不会卡，松开就跳到那个位置。")
H(3, "为什么有时候点开没歌")
P("因为它依赖网易云的第三方接口，接口挂了、限流了、你网络不通，都会加载不出来。",
  "这时候页面会把失败的原因写出来，给一个重试按钮，不会白屏，也不会让你以为是自己的问题。",
  "具体怎么实现的，写在后面的「音乐播放器原理」那一页。")

flush()

# 原理这一页
H(1, "音乐播放器原理")
P("Template = 音乐播放器原理")
H(2, "音乐播放器原理")
P("这一页讲这个播放器是怎么拼起来的。不讲怎么写前端，讲它为什么能响。")
H(3, "歌是从哪来的")
P("站里没有存歌，一首 mp3 都没有，全是从网易云那边拿的。",
  "拿的方法是走一个叫 Meting 的第三方接口，它把网易云的歌单翻译成一段 JSON。")
P("我们只要知道歌单的 id，就能问它要歌单的名字和里面的歌。")
add_code("""
const METING_API = 'https://api.injahow.cn/meting/?server=netease&type=playlist&id=';
""")
P("type=playlist 是拿歌，type=detail 是拿歌单详情，名字和封面在详情里，两个分开请求。",
  "歌单 id 写在 auto-playlists.json 里，页面打开先读这个文件，读不到就用里头兜底的那一个。")
H(3, "歌是怎么响的")
P("真正负责响的是浏览器自带的一个 audio 标签，它不需要任何库，也不需要插件。",
  "每一首歌有一个地址，把地址塞进 audio 的 src，再调用 play()，它就开始放。")
add_code("""
audioPlayer.src = song.url;
audioPlayer.play();
""")
P("地址是网易云的外链格式，结尾带歌曲 id，打开会跳转到真正的 mp3 文件。",
  "这个外链只给 128kbps，想听高音质得登录，所以这里没有做，也不打算做。",
  "暂停就是 pause()，切歌就是换 src 再 play()，从头开始是 currentTime = 0。")
H(3, "列表是怎么变成页面的")
P("接口给的是一串 JSON，每一首里面有 id、name、artist、pic 这些字段。",
  "代码里把它整理成一个对象：标题、歌手、专辑、时长、封面、播放地址，再存进歌单对象里。")
P("页面上的列表就是拿这个数组循环出来的，每一项绑定一个点击事件，点谁就把下标传进去。",
  "所以播放这件事本质上只是记住两个数：现在在哪个歌单，现在第几首。")
H(3, "进度条是怎么跟着走的")
P("audio 有一个 timeupdate 事件，播放的时候它一秒会触发好几次。",
  "每次把当前播放时间除以总时长再乘一百，就是进度条该在的位置。")
add_code("""
audioPlayer.addEventListener('timeupdate', updateProgress);

function updateProgress() {
    if (isNaN(audioPlayer.duration)) return;
    var progress = (audioPlayer.currentTime / audioPlayer.duration) * 100;
    progressBar.value = progress;
}
""")
P("反过来，拖动进度条是拿百分比乘总时长，写回 currentTime，声音就跳过去了。",
  "音量更简单，audio 的 volume 是 0 到 1，界面上是 0 到 100，除一下就行。")
H(3, "上一首下一首随机循环")
P("顺序播放就是下标加一，到了最后一首回到 0；上一首反过来，第一首再往前就到最后一首。",
  "随机播放是随机一个下标，但是要和当前这个不一样，不然点下一首可能看起来没反应。")
add_code("""
do {
    newIndex = Math.floor(Math.random() * playlist.songs.length);
} while (newIndex === currentSongIndex && playlist.songs.length > 1);
""")
P("单曲循环是另一回事，它不换歌，是在播放结束的时候把时间归零再放一遍。",
  "所以循环和随机不是一回事，一个是顺序，一个是重复，别混在一起写。")
add_code("""
function handleAudioEnd() {
    if (isRepeat) {
        audioPlayer.currentTime = 0;
        audioPlayer.play();
    } else {
        playNextSong();
    }
}
""")
H(3, "加载失败为什么要写那么多代码")
P("第三方接口随时会挂，所以每个请求都加了 15 秒超时，一个歌单失败会重试两次。",
  "全部失败的时候不白屏，而是把错误原样写出来，给一个重试按钮，再给一个手动填歌单的入口。")
P("封面地址是二手的，可能跳转好几次才到真正的图，所以拿封面的时候要跟着跳转走，拿到最后的地址再显示。",
  "这些代码看着啰嗦，但正是它们让这个页面大部分时候还能用。")
H(3, "为什么不用后端")
P("整个站是静态的，放在哪都能跑，不需要服务器，也不需要数据库，更不用续费。",
  "代价是所有请求都在浏览器里发，接口哪天不让跨域了，这边就一起完蛋。",
  "所以这个播放器属于能用，但不能指望它一直能用，这一点得提前说清楚。")

flush()
doc.save(SRC)
print("saved", len(doc.paragraphs), len(doc.tables))
