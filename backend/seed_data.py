# -*- coding: utf-8 -*-
"""
CultureFlow 数据扩充脚本（可重复执行，幂等）

使用方式：
    cd backend
    python seed_data.py [模块名]

模块名可选：
    cities     同步 data/cities.json 到数据库 cities 表（含艺术家/地标/事件扩充）
    timeline   只灌入时间线事件
    archive    只灌入文化宝库藏品
    posts      扩充帖子/评论/行为
    all        全部执行（默认）
"""
import sqlite3
import json
import sys
import os
from datetime import datetime, timedelta

DATABASE = 'cultureflow.db'

# ========================================================
#  时间线事件数据（街头文化里程碑）
# ========================================================

TIMELINE_EVENTS = [
    # === 1970年代：街头文化的诞生 ===
    (1973, 8, "Hip-Hop诞生于纽约布朗克斯", "DJ Kool Herc在Sedgwick大道1520号公寓的派对上首次使用两台唱机循环鼓点段落（Breakbeat），标志着Hip-Hop文化的诞生。", "hiphop", "HUB_001", 10),
    (1974, 11, "Afrika Bambaataa创立Zulu Nation", "Zulu Nation组织成立，奠定了Hip-Hop四大元素（MC、DJ、B-Boy、Graffiti）的文化框架。", "hiphop", "HUB_001", 9),
    (1975, 6, "Z-Boys崛起，定义街式滑板", "加州Dogtown的Zephyr滑板队（Z-Boys）开创了城市游泳池滑板风格，将冲浪动作引入滑板。", "skateboard", "HUB_006", 10),
    (1977, 7, "纽约地铁涂鸦黄金年代开启", "TAKI 183、Lee Quinones等涂鸦写手在地铁车厢留下作品，掀起Subway Art运动。", "graffiti", "HUB_001", 9),
    (1979, 10, "《Rapper's Delight》成为首支商业Hip-Hop单曲", "Sugarhill Gang发行《Rapper's Delight》，Hip-Hop走出社区进入主流榜单。", "hiphop", "HUB_001", 9),

    # === 1980年代：商业化与全球扩散 ===
    (1982, 4, "电影《Wild Style》上映", "首部Hip-Hop电影记录了纽约街头的真实文化场景，将四大元素呈现给全世界。", "hiphop", "HUB_001", 9),
    (1983, 9, "Run-DMC出道", "Run-DMC发行同名首专，以硬核风格和Adidas运动鞋时尚革新Hip-Hop形象。", "hiphop", "HUB_001", 8),
    (1984, 1, "纪录片《Style Wars》播出", "PBS播出涂鸦纪录片，让世界了解纽约地铁涂鸦的艺术性和社会冲突。", "graffiti", "HUB_001", 9),
    (1985, 5, "Tony Hawk以14岁身份成为职业滑手", "未来传奇Tony Hawk在14岁成为Bones Brigade职业队员，开启滑板新时代。", "skateboard", "HUB_006", 8),
    (1986, 7, "Run-DMC × Aerosmith《Walk This Way》", "Hip-Hop与摇滚跨界合作打破种族壁垒，登顶Billboard榜单。", "hiphop", "HUB_001", 9),
    (1988, 8, "N.W.A发行《Straight Outta Compton》", "西海岸Gangsta Rap正式崛起，洛杉矶Compton成为Hip-Hop新中心。", "hiphop", "HUB_006", 10),
    (1989, 11, "柏林墙倒塌，东边画廊形成", "1.3公里的柏林墙残段被国际艺术家绘制，形成全球最长的露天涂鸦画廊。", "graffiti", "HUB_004", 10),

    # === 1990年代：多元化与亚文化爆发 ===
    (1991, 3, "Vans Warped Tour前身——滑板巡回赛诞生", "滑板/朋克/Hip-Hop跨界巡演开始流行，街头文化形成生态联盟。", "skateboard", "HUB_006", 7),
    (1993, 11, "Wu-Tang Clan发行《36 Chambers》", "纽约史泰登岛9人组合改写Hip-Hop制作美学，影响整个90年代。", "hiphop", "HUB_001", 9),
    (1994, 4, "原宿里原宿潮流文化兴起", "藤原浩、NIGO等人在东京原宿开设古着店和独立潮牌，定义日式街头时尚。", "fashion", "HUB_003", 9),
    (1995, 7, "X Games首次在罗德岛举办", "ESPN举办的极限运动盛会让滑板正式进入主流体育视野。", "skateboard", "HUB_006", 9),
    (1996, 9, "Tupac Shakur在拉斯维加斯遇害", "东西海岸说唱对立达到顶点，2Pac的逝世改变了Hip-Hop的暴力叙事。", "hiphop", "HUB_006", 10),
    (1997, 4, "Banksy首次在布里斯托公开作品", "匿名街头艺术家Banksy开始在英国西南部留下模板涂鸦，未来将震撼世界。", "graffiti", "HUB_002", 9),
    (1999, 6, "Tony Hawk在X Games完成900度转体", "滑板史上首次900度旋转完成，被誉为不可能动作，引爆全球关注。", "skateboard", "HUB_006", 10),

    # === 2000年代：数字时代与商业巅峰 ===
    (2001, 7, "Apple iPod发布，改变音乐传播", "数字音乐时代到来，Hip-Hop通过iTunes快速全球化传播。", "music", "HUB_006", 7),
    (2002, 10, "Eminem电影《8 Mile》上映", "Detroit说唱故事登上大银幕，让Battle Rap进入主流文化视野。", "hiphop", "HUB_001", 8),
    (2003, 11, "《Tony Hawk's Pro Skater 4》风靡全球", "滑板游戏成为青少年了解街头文化的重要入口。", "skateboard", "HUB_006", 7),
    (2004, 3, "Supreme进入潮流文化主流视野", "原本只是滑板店的Supreme开始与Louis Vuitton等高端品牌联名前期试水。", "fashion", "HUB_001", 8),
    (2005, 9, "Kanye West在飓风募捐直播炮轰小布什", "Hip-Hop艺人首次在主流电视场合公开政治表态，影响行业立场。", "hiphop", "HUB_001", 7),
    (2006, 2, "Banksy洛杉矶展览《Barely Legal》", "三天展览吸引超过3万人，街头艺术正式走入画廊和拍卖市场。", "graffiti", "HUB_006", 8),
    (2008, 11, "Kanye West发行《808s & Heartbreak》", "Auto-Tune和电子节拍重新定义Hip-Hop，催生Trap、Cloud Rap等新流派。", "hiphop", "HUB_001", 9),
    (2009, 6, "Off-White前身——Pyrex Vision创立", "Virgil Abloh开始街头设计实验，将奢侈品与街头美学融合的先驱。", "fashion", "HUB_001", 8),

    # === 2010年代：全球化与高端化 ===
    (2010, 7, "Tyler, The Creator与Odd Future崛起", "南加州青少年Skate Punk × Rap组合在YouTube爆红，重新定义青年文化。", "hiphop", "HUB_006", 8),
    (2011, 3, "5 Pointz成为纽约涂鸦圣地", "皇后区5 Pointz成为全球涂鸦艺术家朝圣地，吸引上百名街头艺术家创作。", "graffiti", "HUB_001", 9),
    (2012, 8, "PSY《江南Style》全球爆红", "韩国K-Pop首次登顶YouTube榜首，K-HipHop和韩式街头文化迎来全球关注。", "hiphop", "HUB_005", 8),
    (2013, 11, "5 Pointz被涂白，涂鸦界震怒", "业主一夜间将5 Pointz外墙涂白，引发全球街头艺术家联署抗议。", "graffiti", "HUB_001", 9),
    (2014, 6, "Off-White品牌正式成立", "Virgil Abloh在米兰创立Off-White，引领街头潮流奢侈化浪潮。", "fashion", "HUB_007", 9),
    (2015, 10, "Drake引爆6 God风潮", "Drake和OVO厂牌让多伦多成为新的Hip-Hop全球中心。", "hiphop", "HUB_013", 8),
    (2016, 8, "中国《中国新说唱》立项筹备", "爱奇艺开始筹备首档中文说唱选秀，为2017年的爆发铺路。", "hiphop", "HUB_008", 7),
    (2017, 6, "《中国有嘻哈》播出，中文说唱破圈", "首季节目让GAI、PG One、TT等中国Rapper成为全国偶像，中文Hip-Hop进入主流。", "hiphop", "HUB_008", 10),
    (2017, 9, "LV × Supreme联名引爆潮流圈", "百年奢侈品与街头品牌历史性联名，标志着街头文化彻底主流化。", "fashion", "HUB_007", 10),
    (2018, 2, "印度电影《Gully Boy》开拍", "孟买街头说唱故事被搬上银幕，DIVINE和Naezy的故事传遍南亚。", "hiphop", "HUB_018", 8),
    (2019, 4, "Banksy巴黎装置艺术亮相", "Banksy在巴黎多个地点留下与移民议题相关的涂鸦作品。", "graffiti", "HUB_007", 8),

    # === 2020年代：奥运殿堂与AI变革 ===
    (2020, 7, "Travis Scott虚拟演唱会《Astronomical》", "Travis Scott在《Fortnite》举办虚拟演唱会，2700万观众观看，开启虚拟演唱会时代。", "hiphop", "HUB_001", 9),
    (2020, 8, "滑板首次进入东京奥运会", "国际奥委会正式将滑板纳入奥运项目，街头文化登上最高竞技殿堂。", "skateboard", "HUB_003", 10),
    (2021, 7, "13岁日本滑手西矢椛夺奥运金牌", "西矢椛在东京奥运街式滑板赢得金牌，成为日本最年轻奥运冠军之一。", "skateboard", "HUB_003", 9),
    (2021, 11, "Virgil Abloh逝世，街头文化哀悼", "Off-White创始人Virgil Abloh因病去世，街头潮流圈集体哀悼。", "fashion", "HUB_007", 9),
    (2022, 3, "Travis Scott Astroworld事件后续影响", "Astroworld事件促使全球音乐节加强安全规范。", "hiphop", "HUB_001", 7),
    (2022, 10, "Banksy乌克兰系列作品", "Banksy现身乌克兰被战火摧毁的城镇留下7幅作品，引发全球关注。", "graffiti", "HUB_014", 9),
    (2023, 5, "AI生成街头艺术引发版权争议", "MidJourney等AI绘画工具开始模仿Banksy风格，街头艺术圈引发原创性讨论。", "graffiti", "HUB_001", 8),
    (2023, 8, "Hip-Hop诞生50周年", "全球举办Hip-Hop 50周年纪念活动，纽约Yankee Stadium万人庆典。", "hiphop", "HUB_001", 10),
    (2024, 7, "巴黎奥运会霹雳舞首次成为正式项目", "霹雳舞（Breaking）作为奥运正式项目首次亮相，B-Boy/B-Girl登上奥运殿堂。", "breaking", "HUB_007", 10),
    (2024, 8, "中国B-Girl刘清漪获奥运银牌", "中国选手刘清漪在巴黎奥运霹雳舞决赛获得银牌，创造中国Breaking历史。", "breaking", "HUB_008", 9),
    (2025, 3, "上海西岸街头文化双年展", "上海西岸艺术中心举办首届国际街头文化双年展，汇聚全球50位艺术家。", "street", "HUB_008", 8),
    (2025, 9, "全球首个VR涂鸦博物馆上线", "虚拟现实涂鸦体验平台让全球用户可以参观已消失的5 Pointz等历史涂鸦地标。", "graffiti", "HUB_001", 8),
    (2026, 1, "TikTok重塑Hip-Hop单曲传播路径", "短视频平台成为新单曲最重要的发酵渠道，传统电台影响力进一步下降。", "hiphop", "HUB_006", 7),
    (2026, 3, "CultureFlow全球街头文化平台启动", "整合24座街头文化重镇、200+艺术家、50+大事件的全球街头文化探索平台正式上线。", "street", "HUB_001", 9),

    # === 中国本土补充 ===
    (1998, 5, "北京嘻哈圈萌芽", "北京地下俱乐部等场所成为中国早期Hip-Hop爱好者聚集地。", "hiphop", "HUB_008", 6),
    (2003, 7, "中国首个职业滑板赛事在上海举办", "SMP滑板公园在上海建成，举办首届中国职业滑板巡回赛。", "skateboard", "HUB_008", 7),
    (2010, 10, "北京798艺术区涂鸦墙形成", "798工厂园区聚集大量街头艺术家，形成中国最具规模的城市涂鸦区。", "graffiti", "HUB_008", 7),
    (2019, 11, "GAI出战《歌手》登顶热搜", "中文说唱进入综艺主流舞台，地下文化全面破圈。", "hiphop", "HUB_008", 8),
    (2024, 6, "杭州亚运会霹雳舞赛事举办", "杭州亚运会霹雳舞项目向公众展现Breaking文化，培育中国新一代B-Boy群体。", "breaking", "HUB_008", 7),
]


# ========================================================
#  文化宝库藏品数据
# ========================================================

ARCHIVE_ITEMS = [
    # === 音乐类（12条）===
    ("《Illmatic》", "music", "hiphop", "Nas", 1994,
     "Nas首张专辑，诞生于纽约皇后区，被公认为史上最伟大Hip-Hop专辑之一，完美描绘90年代纽约街头生活。",
     ["经典专辑", "东海岸说唱", "90年代", "纽约街头"]),
    ("《The Chronic》", "music", "hiphop", "Dr. Dre", 1992,
     "Dr. Dre首张个人专辑，定义了西海岸G-Funk风格，开启了Death Row唱片王朝，让Snoop Dogg一举成名。",
     ["经典专辑", "西海岸说唱", "G-Funk", "洛杉矶"]),
    ("《菊豆》中国新说唱金曲合集", "music", "hiphop", "GAI/VAVA/艾热", 2017,
     "《中国有嘻哈》走红的作品精选，标志中文说唱从地下走向主流，GAI的江湖说唱、VAVA的多样风格引领风潮。",
     ["中国Hip-Hop", "综艺爆款", "说唱", "破圈"]),
    ("《Astroworld》", "music", "hiphop", "Travis Scott", 2018,
     "Travis Scott第三张录音室专辑，以休斯顿关闭的Astroworld游乐园为灵感，融合比喻和戏剧化的制作风格。",
     ["当代经典", "陷阱说唱", "游乐园", "休斯顿"]),
    ("《good kid, m.A.A.d city》", "music", "hiphop", "Kendrick Lamar", 2012,
     "Kendrick Lamar首张主流厂牌专辑，讲述康普顿少年成长故事，被Pitchfork等媒体评为10年代最佳专辑。",
     ["Concept Album", "康普顿", "西海岸", "10年代"]),
    ("《1999》", "music", "hiphop", "Joey Bada$$", 2012,
     "纽约布鲁克林少年Joey Bada$$的混音带，复兴90年代东海岸Boom Bap风格，被称为嘻哈新希望。",
     ["混音带", "东海岸复兴", "布鲁克林", "青年文化"]),
    ("巜Be》", "music", "hiphop", "Common", 2005,
     "Kanye West操刀制作的经典专辑，将Hip-Hop与社会意识完美融合，获格莱美最佳说唱专辑。",
     ["社会意识", "芝加哥说唱", "Kanye制作", "格莱美"]),
    ("《Enter the Wu-Tang (36 Chambers)》", "music", "hiphop", "Wu-Tang Clan", 1993,
     "Wu-Tang Clan首张专辑，史泰登岛9人组以功夫片采样和独特制作颠覆Hip-Hop格局。",
     ["经典专辑", "东海岸", "史泰登岛", "功夫美学"]),
    ("《Ready to Die》", "music", "hiphop", "The Notorious B.I.G.", 1994,
     "Biggie首张专辑，布鲁克林街头故事的史诗级叙述，东西海岸对抗时期的东岸代表作。",
     ["East Coast", "布鲁克林", "经典", "匪帮说唱"]),
    ("《Madvillainy》", "music", "hiphop", "Madvillain (MF DOOM × Madlib)", 2004,
     "地下Hip-Hop里程碑，抽象意识流歌词与疯狂采样的化学反应，影响了整个另类说唱场景。",
     ["地下", "抽象", "经典", "独立说唱"]),
    ("《400 Degreez》", "music", "hiphop", "Juvenile", 1998,
     "新奥尔良Bounce流派代表作，Cash Money唱片黄金年代的标志性专辑，带动南部说唱崛起。",
     ["南部说唱", "Bounce", "新奥尔良", "Cash Money"]),
    ("《Heaux Tales》", "music", "hiphop", "Jazmine Sullivan", 2021,
     "R&B/Hip-Hop跨界作品，以女性视角探讨爱情、欲望和独立话题，获格莱美多项提名。",
     ["R&B", "女性视角", "当代", "独立声音"]),

    # === 视频/电影类（10条）===
    ("《Wild Style》", "video", "hiphop", "Charlie Ahearn", 1983,
     "第一部Hip-Hop主题电影，记录了纽约南布朗克斯真实的涂鸦、说唱、街舞场景，街头文化融入电影史。",
     ["Hip-Hop电影", "涂鸦", "布朗克斯", "四元素"]),
    ("《Style Wars》", "video", "graffiti", "Tony Silver", 1983,
     "关于纽约地铁涂鸦文化的纪录片，记录了涂鸦写手与市政府之间的斗争，被誉为涂鸦圣经。",
     ["纪录片", "涂鸦", "地铁", "纽约地下"]),
    ("《8 Mile》", "video", "hiphop", "Curtis Hanson", 2002,
     "Eminem半自传电影，底特律白人Rapper在Battle中证明自己的故事，Lose Yourself获奥斯卡最佳原创歌曲。",
     ["Eminem", "底特律", "Battle Rap", "奥斯卡"]),
    ("《Dogtown and Z-Boys》", "video", "skateboard", "Stacy Peralta", 2001,
     "记录70年代威尼斯海滩Z-Boys滑板队的纪录片，展示了滑板从冲浪分支到极限运动的蜕变。",
     ["滑板", "Z-Boys", "威尼斯海滩", "极限运动"]),
    ("《Beat Street》", "video", "hiphop", "Stan Lathan", 1984,
     "将Breakdance推向全球的经典电影，布朗克斯B-Boy的故事让全世界开始学习Breaking。",
     ["Breaking", "布朗克斯", "舞蹈电影", "80年代"]),
    ("《The Banksy Story》", "video", "graffiti", "Banksy", 2010,
     "Banksy导演的《Exit Through the Gift Shop》获奥斯卡提名，改变了街头艺术被主流认可的方式。",
     ["Banksy", "涂鸦", "街头艺术", "纪录片"]),
    ("《Skate Kitchen》", "video", "skateboard", "Crystal Moselle", 2018,
     "聚焦纽约女子滑板团队的真实故事，打破滑板运动的性别刻板印象，HBO改编为剧集。",
     ["女子滑板", "纽约", "性别", "街头文化"]),
    ("《Bones Brigade: An Autobiography》", "video", "skateboard", "Stacy Peralta", 2012,
     "回顾Tony Hawk、Rodney Mullen等滑板传奇组成的Bones Brigade团队的崛起历程。",
     ["滑板传奇", "Bones Brigade", "纪录片", "90年代"]),
    ("《Neighborhood Tokyo》", "video", "street", "原宿街头纪录片", 2019,
     "记录东京里原宿从90年代至今的街头文化演变，采访NIGO、藤原浩等潮流关键人物。",
     ["东京", "原宿", "潮流", "街头时尚"]),
    ("《Gully Boy》", "video", "hiphop", "Zoya Akhtar", 2019,
     "基于孟买Rapper DIVINE和Naezy真实故事改编，展示印度街头说唱的崛起。",
     ["宝莱坞", "印度说唱", "孟买", "街头故事"]),

    # === 图集/画廊类（10条）===
    ("5 Pointz壁画集", "gallery", "graffiti", "全球涂鸦艺术家", 2002,
     "纽约皇后区5 Pointz工厂的涂鸦作品合集，被称为涂鸦界的西斯廷教堂，2014年被涂白。",
     ["涂鸦圣地", "纽约", "壁画", "已消失"]),
    ("Banksy街头作品全集", "gallery", "graffiti", "Banksy", 2005,
     "匿名英国涂鸦艺术家Banksy全球街头作品的完整收录，涵盖从布里斯托到加沙的经典墙画。",
     ["Banksy", "街头艺术", "社会评论", "全球巡展"]),
    ("东京街头时尚编年史", "gallery", "fashion", "原宿潮流档案", 2010,
     "东京原宿/表参道/涩谷街头时尚的影像记录，从90年代古着到当代Hi-Street风格演变。",
     ["东京时尚", "原宿", "潮牌", "风格演变"]),
    ("滑板公园设计图鉴", "gallery", "skateboard", "ArchDaily街头项目", 2018,
     "全球最具设计感的滑板公园摄影集，从伦敦Southbank到东京Murasaki Park的建筑美学。",
     ["滑板公园", "建筑", "公共空间", "城市设计"]),
    ("嘻哈名人时尚档案", "gallery", "fashion", "街头摄影档案馆", 2015,
     "从Run-DMC的Adidas到Kanye的Yeezy，Hip-Hop时尚50年视觉历史。",
     ["嘻哈时尚", "名人穿搭", "潮牌", "文化碰撞"]),
    ("布鲁克林街头壁画地图", "gallery", "graffiti", "Bushwick Collective", 2012,
     "纽约布鲁克林Bushwick社区的大型户外壁画项目，每年邀请全球涂鸦艺术家创作新墙面。",
     ["布鲁克林", "社区艺术", "壁画", "国际艺术家"]),
    ("柏林墙艺术图集", "gallery", "graffiti", "East Side Gallery", 1990,
     "柏林东边画廊的1.3公里露天画廊摄影记录，各国艺术家在柏林墙废墟上的创作。",
     ["柏林墙", "东边画廊", "历史地标", "政治艺术"]),
    ("圣保罗Batman Alley涂鸦长廊", "gallery", "graffiti", "Vila Madalena社区", 2000,
     "巴西圣保罗Vila Madalena区的涂鸦小巷，南美最集中的街头艺术长廊。",
     ["圣保罗", "Batman Alley", "南美涂鸦", "彩色世界"]),
    ("Breaking舞步图谱", "gallery", "breaking", "Rock Steady Crew", 2005,
     "B-Boy经典舞步的连拍影像集，定格Freeze、风车、头转等标志性动作的视觉美感。",
     ["Breaking", "B-Boy", "舞步", "街舞文化"]),
    ("上海莫干山路涂鸦墙档案", "gallery", "graffiti", "M50艺术区", 2006,
     "上海M50艺术园区莫干山路涂鸦墙的历年作品记录，见证中国街头艺术发展。",
     ["上海", "M50", "中国涂鸦", "艺术区"]),
]


# ========================================================
#  社区数据：新增帖子（标题, 用户ID, 类别, 城市图片, 内容）
# ========================================================

EXTRA_POSTS = [
    # === 嘻哈类 ===
    ("孟菲斯Three 6 Mafia对当代Trap的影响", 3, "hiphop", "memphis",
     "Three 6 Mafia在90年代奠定了Trap音乐的基础节奏型，今天Lil Pump、Future等人的作品都能听到孟菲斯之声的影子。最近重听了《Mystic Stylez》，依然觉得Juicy J和DJ Paul的制作前卫到不可思议。"),
    ("东京下北泽地下说唱场景观察", 4, "hiphop", "tokyo",
     "下北泽的小型Live House是日本地下Rap的孵化器，BAD HOP、KOHH早期都在这里演出。最近的Cypher夜每周三举办，门票才1500日元，氛围比涩谷大型场地纯粹得多。"),
    ("孟买Gully Boy五年后：印度说唱的真实生态", 5, "hiphop", "mumbai",
     "电影上映五年了，DIVINE和Naezy分别走出了不同道路。Dharavi贫民窟周末依然有Cypher，但商业化趋势让一些老派Rapper担忧街头精神的流失。"),
    ("莫斯科Versus Battle为什么这么火", 6, "hiphop", "moscow",
     "Versus是俄语Battle Rap的最高殿堂，Oxxxymiron vs Slava KPSS的对决在YouTube有4500万播放。比赛规则严苛，没有Beat只有词汇和押韵，纯粹的文字格斗。"),
    ("墨西哥城拉丁说唱的双语美学", 2, "hiphop", "mexicocity",
     "Snow Tha Product的英西双语Rap展示了拉美裔身份的独特美学。墨西哥城的地下场景每周都有新人涌现，Reggaeton和Hip-Hop边界越来越模糊。"),

    # === 滑板类 ===
    ("巴塞罗那MACBA广场为何是滑板圣地", 3, "skateboard", "barcelona",
     "MACBA广场的花岗岩地面和完美的Manny Pad让全球滑手心驰神往。Eric Koston、Daewon Song都把这里作为必到spot。注意周末警察会驱赶，工作日下午两点后最安全。"),
    ("Tony Hawk 900度转体25周年回顾", 4, "skateboard", "losangeles",
     "1999年X Games那个历史性瞬间至今依然震撼。25年过去了，能在大U池稳定完成900的滑手不超过20人。今年Tony Hawk Foundation会在洛杉矶举办纪念活动。"),
    ("孟菲斯滑板社群的非裔表达", 5, "skateboard", "memphis",
     "南方城市的滑板场景一直被低估。孟菲斯的Forrest Hill滑板公园里黑人滑手比例超过60%，他们用滑板讲述贫民区青年的故事。"),
    ("东京Murasaki Park：日式街式滑板的标杆", 6, "skateboard", "tokyo",
     "Murasaki Park是2021东京奥运滑板赛的训练基地，公园设计参考了真实街头障碍物比例。最值得一提的是地面平整度，可以做出90%以上的连续Trick。"),
    ("奥运滑板出来后女子滑手地位变化", 2, "skateboard", "tokyo",
     "西矢椛13岁夺金后，全球女子滑板的赞助和媒体关注上升了200%。最近Sky Brown和Rayssa Leal的对决成为流量焦点，这是男子项目从未享有的待遇。"),

    # === 涂鸦类 ===
    ("圣保罗Os Gemeos：双胞胎兄弟改写涂鸦史", 3, "graffiti", "saopaulo",
     "Os Gemeos的标志性黄色人物从巴西街头蔓延到全世界，包括为U2设计专辑封面。他们将巴西民俗融入街头艺术，证明本土文化可以走向国际。"),
    ("柏林RAW-Gelände的涂鸦合法墙体系", 4, "graffiti", "berlin",
     "柏林对待涂鸦比纽约宽容，RAW-Gelände和Mauerpark设有合法墙面，每周一刷新作品。这种政策反而催生了更高水平的作品，因为艺术家有时间精心创作。"),
    ("Banksy乌克兰系列：街头艺术的政治表达", 5, "graffiti", "moscow",
     "Banksy在乌克兰废墟上的7幅作品再次证明了街头艺术的政治力量。其中体操女孩在废墟上倒立的画面被评论为21世纪最有力的反战艺术。"),
    ("上海M50涂鸦墙历年变化", 6, "graffiti", "shanghai",
     "莫干山路涂鸦墙从2006年至今每年都在变化，记录了中国街头艺术从模仿到原创的过程。今年新增了多位海外艺术家驻地项目作品。"),
    ("墨西哥城Tepito涂鸦区导览", 2, "graffiti", "mexicocity",
     "Tepito是墨西哥城最敢于直面社会议题的涂鸦区，从毒品战争到选举舞弊，墙面上能看到拉美社会的所有矛盾。安全提示：白天结伴前往。"),

    # === 时尚类 ===
    ("NIGO × A Bathing Ape品牌哲学", 3, "fashion", "tokyo",
     "NIGO把美国Hip-Hop审美和日本工匠精神融合，开创了里原宿风格。现在他执掌Kenzo，依然保持街头基因。Bape猿头标志已成为全球潮流的通用语。"),
    ("Off-White解构主义：Virgil Abloh的遗产", 4, "fashion", "paris",
     "Virgil Abloh去世后，他的引号设计、斑马线条带等元素被无数品牌模仿。Off-White本身价值大涨，二级市场的早期作品价格翻倍。"),
    ("Supreme Box Logo文化解析", 5, "fashion", "newyork",
     "Supreme的Box Logo是街头服饰史上最简单也最有标志性的设计。每周四上午11点的Drop已成为全球潮人的仪式。最贵的红色Box Logo Tee在eBay成交价超过2万美元。"),
    ("首尔江南区潮流店导览", 6, "fashion", "seoul",
     "江南区的Garosu-gil、Hannam-dong是韩国潮流的两大中心。ADER ERROR、KIRSH等本土品牌从这里走向全球。推荐周三去，新品上架最齐全。"),

    # === 街头综合类 ===
    ("香港深水埗的街头文化生态", 4, "street", "hongkong",
     "深水埗是香港最有街头味的区域：广东话Rap、本地涂鸦、街头摄影集中在这几条街上。Apliu Street的二手市场能找到罕见的80年代Hip-Hop黑胶。"),
    ("阿姆斯特丹NDSM Wharf废弃船坞涂鸦区", 5, "street", "amsterdam",
     "NDSM船坞是欧洲最大的街头艺术开放区，地铁艺术家可以申请合法创作。每月第一个周六有公开导览，由当地涂鸦协会组织。"),
    ("迈阿密Wynwood Walls的商业化争议", 6, "street", "miami",
     "Wynwood Walls从草根涂鸦区变成网红打卡点，年轻艺术家抱怨房租上涨被迫离开。这是全球街头艺术区的共同命运：被发现、被消费、被驱逐。"),
    ("开普敦Woodstock涂鸦区的种族叙事", 2, "street", "capetown",
     "Woodstock的涂鸦墙记录了南非种族隔离后的社会重建。年轻艺术家用墙面探讨身份认同、不平等议题，比任何文献都更直接有力。"),

    # === Breaking类 ===
    ("中国B-Girl刘清漪奥运银牌之路", 3, "breaking", "shanghai",
     "刘清漪从上海的舞蹈室一路Battle到巴黎奥运。她的Power Move组合在女子组属于顶级水平。中国Breaking圈预计未来5年会迎来快速增长期。"),
    ("Red Bull BC One世界总决赛历年回顾", 4, "breaking", "berlin",
     "Red Bull BC One从2004至今已举办20届，全球B-Boy的最高殿堂。Lilou、Hong 10、Issei是不同时代的代表。2024年的世界总决赛门票3分钟售罄。"),

    # === 音乐类（属于一般music） ===
    ("从黑胶到流媒体：Hip-Hop载体革命", 5, "music", "newyork",
     "DJ Kool Herc在1973年用两台唱机开启了Hip-Hop，今天的TikTok短视频又一次重塑了单曲制作逻辑。每一次载体革命都让Hip-Hop以新方式触达年轻人。"),
    ("孟菲斯Stax录音室：南部音乐的圣地", 6, "music", "memphis",
     "Stax出品了Isaac Hayes、Otis Redding等传奇，深南灵魂乐的根脉就在这里。今天Stax博物馆开放，是了解Hip-Hop音乐前史的必访之地。"),

    # === 时尚类补充 ===
    ("巴塞罗那独立潮牌：地中海街头美学", 2, "fashion", "barcelona",
     "Brava Fabrics、ÉCAILLE等巴塞罗那本土潮牌融合了西班牙艺术传统和当代街头剪裁。价格比北欧潮牌亲民40%。"),
]


# ========================================================
#  评论模板：用户对帖子的真实风格回复
# ========================================================

EXTRA_COMMENTS_TEMPLATE = [
    # (post_index, user_id, parent_offset, content)
    # post_index 是 EXTRA_POSTS 的索引（0-based）
    # parent_offset 表示回复哪条评论，None=顶级评论
    (0, 4, None, "Three 6 Mafia在Memphis的影响真的被低估了，《Mystic Stylez》到现在还在听"),
    (0, 5, None, "Trap这种节奏感最早就是他们玩出来的，现在的Producer都欠他们一份"),
    (0, 6, 0, "+1，DJ Paul的Chopped & Screwed开创了一种听觉美学"),
    (1, 3, None, "下北泽周三的Cypher我去过几次，BAD HOP的YZERR当年就在那里被发现"),
    (1, 5, None, "日本地下场景的可爱之处就是票价不离谱，纯粹靠氛围"),
    (2, 4, None, "Naezy后来转型了，可惜的是没了早期的锐气，DIVINE还在保持"),
    (2, 6, None, "Dharavi贫民窟的Cypher真的有种生存感，跟商业演出完全不同"),
    (3, 2, None, "Oxxxymiron vs Slava KPSS那场Battle是历史级别，俄语原文听起来更震撼"),
    (4, 5, None, "Snow Tha Product的双语Flow切换太自然，技术派代表"),
    (5, 4, None, "MACBA下午两点警察确实不在，但要避开周末游客"),
    (5, 6, 9, "工作日去过几次，氛围真的开放，全世界滑手聚在一起"),
    (6, 3, None, "900度到现在依然是滑板的天花板动作，意义远超商业宣传"),
    (6, 5, None, "Tony Hawk现在50多岁还能做出大量难度Trick，神级体能"),
    (7, 2, None, "南方滑板社群一直被忽视，孟菲斯、休斯顿都有很强的地下场景"),
    (8, 4, None, "Murasaki Park的地面真的太爽了，回国后我家附近的滑板场感觉是地狱模式"),
    (9, 5, None, "西矢椛的金牌彻底改变了女子滑板的商业价值"),
    (9, 6, None, "Sky Brown和Rayssa的对决感觉比男子组还精彩"),
    (10, 3, None, "Os Gemeos把巴西童趣带到世界，真的是文化输出的好例子"),
    (11, 4, None, "RAW-Gelände的合法墙模式应该推广，能减少非法涂鸦带来的社会冲突"),
    (12, 5, None, "Banksy乌克兰系列里那个倒立体操女孩，看了一次就忘不了"),
    (13, 6, None, "M50每次去都能看到新作品，喜欢这种持续更新的状态"),
    (14, 2, None, "Tepito确实危险但内容真的最直接，社会议题表达毫无修饰"),
    (15, 4, None, "Bape的猿头是亚洲潮流走向世界的里程碑"),
    (16, 5, None, "Virgil Abloh的遗产远超时尚本身，他证明黑人设计师可以掌舵奢侈品"),
    (17, 6, None, "Box Logo的Drop文化已经成为全球潮人共同语言"),
    (18, 3, None, "Hannam-dong的小众品牌质量真的好，比江南那些大店有意思"),
    (19, 5, None, "深水埗的Apliu Street淘到过一张1985年的Public Enemy黑胶，太开心"),
    (20, 6, None, "NDSM周六的导览强烈推荐，可以认识本地涂鸦圈子"),
    (21, 4, None, "Wynwood真的成了网红打卡，原来那种粗粝感被精修没了"),
    (22, 3, None, "Woodstock的墙比任何博物馆都更能教你南非历史"),
    (23, 5, None, "刘清漪在巴黎那套动作组合真的很惊艳，期待她未来五年"),
    (23, 6, 33, "中国Breaking圈已经在快速崛起，下届洛杉矶奥运很期待"),
    (24, 2, None, "Red Bull BC One是全球B-Boy/B-Girl的奥林匹克"),
    (25, 4, None, "Kool Herc那两台唱机改变了世界，TikTok又一次革命了传播逻辑"),
    (26, 6, None, "Stax博物馆我去过，看到Otis Redding的吉他直接起鸡皮疙瘩"),
    (27, 3, None, "巴塞罗那的本土潮牌设计感强，最近订了几件Brava Fabrics"),
    # 给老帖也添加一些新评论让讨论更活跃
    (None, 2, None, "看完这些深度评论，更想去现场感受这些文化的真实状态了"),
    (None, 3, None, "CultureFlow这个平台真的把全球街头文化串起来了，棒"),
    (None, 4, None, "希望能看到更多本地艺术家的深度专访"),
]


# ========================================================
#  行为日志模板
# ========================================================

EXTRA_BEHAVIORS = [
    # (user_id, action_type, target_id, target_type)
    (2, 'view', 'HUB_006', 'city'), (2, 'view', 'HUB_004', 'city'), (2, 'view', 'HUB_022', 'city'),
    (2, 'favorite', 'HUB_002', 'city'), (2, 'favorite', 'HUB_021', 'city'),
    (3, 'view', 'HUB_001', 'city'), (3, 'view', 'HUB_006', 'city'), (3, 'view', 'HUB_020', 'city'),
    (3, 'favorite', 'HUB_006', 'city'), (3, 'like', '1', 'post'), (3, 'like', '5', 'post'),
    (4, 'view', 'HUB_003', 'city'), (4, 'view', 'HUB_005', 'city'), (4, 'view', 'HUB_024', 'city'),
    (4, 'favorite', 'HUB_003', 'city'), (4, 'like', '2', 'post'),
    (5, 'view', 'HUB_007', 'city'), (5, 'view', 'HUB_021', 'city'), (5, 'view', 'HUB_017', 'city'),
    (5, 'favorite', 'HUB_007', 'city'), (5, 'like', '3', 'post'), (5, 'like', '6', 'post'),
    (6, 'view', 'HUB_008', 'city'), (6, 'view', 'HUB_024', 'city'), (6, 'view', 'HUB_023', 'city'),
    (6, 'favorite', 'HUB_008', 'city'), (6, 'like', '7', 'post'),
    (2, 'view', 'HUB_018', 'city'), (2, 'view', 'HUB_016', 'city'),
    (3, 'view', 'HUB_014', 'city'), (3, 'view', 'HUB_015', 'city'),
    (4, 'view', 'HUB_011', 'city'), (4, 'view', 'HUB_019', 'city'),
    (5, 'view', 'HUB_010', 'city'), (5, 'view', 'HUB_009', 'city'),
    (6, 'view', 'HUB_013', 'city'), (6, 'view', 'HUB_012', 'city'),
    (2, 'like', '4', 'post'), (3, 'like', '8', 'post'), (4, 'like', '9', 'post'),
    (5, 'like', '10', 'post'), (6, 'like', '1', 'post'),
    (2, 'view', '1', 'archive'), (3, 'view', '2', 'archive'), (4, 'view', '13', 'archive'),
    (5, 'view', '23', 'archive'), (6, 'view', '5', 'archive'),
]


# ========================================================
#  灌入函数
# ========================================================

def seed_cities(conn):
    """同步 data/cities.json 到数据库 cities 表（复用 app.load_cities_to_db）"""
    # 直接复用 app.py 中已经处理好字段映射的实现
    try:
        from app import load_cities_to_db
        load_cities_to_db()
        # 统计同步结果
        c = conn.cursor()
        n = c.execute("SELECT COUNT(*) FROM cities").fetchone()[0]
        # 统计扩展数据
        total_a = total_l = total_e = 0
        for r in c.execute("SELECT artists, landmarks, events FROM cities").fetchall():
            total_a += len(json.loads(r[0] or '[]'))
            total_l += len(json.loads(r[1] or '[]'))
            total_e += len(json.loads(r[2] or '[]'))
        print(f"  城市数据: 共 {n} 条 (艺术家 {total_a} 位 / 地标 {total_l} 个 / 事件 {total_e} 个)")
        return n
    except Exception as e:
        print(f"  ! 同步失败: {e}")
        return 0


def seed_timeline(conn):
    """灌入时间线事件（幂等：按 (year, title) 判重）"""
    c = conn.cursor()

    # 创建唯一索引（如不存在）
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_timeline_year_title ON timeline_events(year, title)")

    inserted = 0
    skipped = 0
    for event in TIMELINE_EVENTS:
        year, month, title, desc, category, city_id, importance = event
        try:
            # 使用 picsum 基于标题的 seed 生成稳定封面图
            seed_key = f"timeline{year}{title[:6]}".replace(' ', '')
            image_url = f"https://picsum.photos/seed/{seed_key}/600/300"

            c.execute('''INSERT OR IGNORE INTO timeline_events
                         (year, month, title, description, category, city_id, importance, image_url)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (year, month, title, desc, category, city_id, importance, image_url))
            if c.rowcount > 0:
                inserted += 1
            else:
                skipped += 1
        except Exception as e:
            print(f"  ! 插入失败: {title} - {e}")

    conn.commit()
    print(f"  时间线事件: 新增 {inserted} 条，已存在 {skipped} 条")
    return inserted


def seed_archive(conn):
    """灌入文化宝库（幂等：按 (title, type) 判重）"""
    c = conn.cursor()
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_archive_title_type ON archive_items(title, type)")

    inserted = 0
    skipped = 0
    for item in ARCHIVE_ITEMS:
        title, type_, category, author, year, desc, tags = item
        try:
            seed_key = f"{type_}{title[:8]}".replace(' ', '').replace('《', '').replace('》', '')
            cover_url = f"https://picsum.photos/seed/{seed_key}/600/600"
            media_url = f"https://picsum.photos/seed/{seed_key}_media/1200/800"

            c.execute('''INSERT OR IGNORE INTO archive_items
                         (title, type, category, author, year, description, cover_url, media_url, tags, views, likes)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (title, type_, category, author, year, desc, cover_url, media_url,
                       json.dumps(tags, ensure_ascii=False),
                       (year - 1970) * 137 % 9999,
                       (year - 1970) * 41 % 999))
            if c.rowcount > 0:
                inserted += 1
            else:
                skipped += 1
        except Exception as e:
            print(f"  ! 插入失败: {title} - {e}")

    conn.commit()
    print(f"  文化宝库藏品: 新增 {inserted} 条，已存在 {skipped} 条")
    return inserted


def seed_posts(conn):
    """扩充帖子/评论/行为（幂等：按标题判重）"""
    c = conn.cursor()
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_posts_title ON posts(title)")

    # ---------- 灌入帖子 ----------
    post_id_map = {}  # extra_post_index -> 实际 post_id
    posts_inserted = 0
    posts_skipped = 0

    for idx, post in enumerate(EXTRA_POSTS):
        title, user_id, category, city_seed, content = post
        image_url = f"https://picsum.photos/seed/{city_seed}/800/400"
        try:
            c.execute('''INSERT OR IGNORE INTO posts
                         (user_id, title, content, category, image_url, likes, views)
                         VALUES (?, ?, ?, ?, ?, ?, ?)''',
                      (user_id, title, content, category, image_url,
                       (idx * 73) % 500 + 20,
                       (idx * 211) % 5000 + 100))
            if c.rowcount > 0:
                posts_inserted += 1
                post_id_map[idx] = c.lastrowid
            else:
                posts_skipped += 1
                # 已存在则查询其 id
                row = c.execute("SELECT id FROM posts WHERE title=?", (title,)).fetchone()
                if row:
                    post_id_map[idx] = row[0]
        except Exception as e:
            print(f"  ! 帖子插入失败: {title} - {e}")

    print(f"  社区帖子: 新增 {posts_inserted} 条，已存在 {posts_skipped} 条")

    # ---------- 灌入评论 ----------
    # 为了幂等：先按 (post_id, user_id, content) 判重
    comments_inserted = 0
    comments_skipped = 0
    inserted_comment_ids = {}  # (post_idx, offset_in_template) -> comment_id

    for tpl_idx, tpl in enumerate(EXTRA_COMMENTS_TEMPLATE):
        post_idx, user_id, parent_offset, content = tpl

        # 决定 post_id
        if post_idx is None:
            # 给老帖随机分配（用 tpl_idx 取模）
            old_post_ids = [1, 2, 3, 4, 5]
            post_id = old_post_ids[tpl_idx % len(old_post_ids)]
        else:
            post_id = post_id_map.get(post_idx)
            if post_id is None:
                continue  # 父帖未插入则跳过

        # 决定 parent_id
        parent_id = None
        if parent_offset is not None:
            parent_id = inserted_comment_ids.get(parent_offset)

        # 判重
        existed = c.execute(
            "SELECT id FROM comments WHERE post_id=? AND user_id=? AND content=?",
            (post_id, user_id, content)).fetchone()
        if existed:
            comments_skipped += 1
            inserted_comment_ids[tpl_idx] = existed[0]
            continue

        try:
            c.execute('''INSERT INTO comments
                         (post_id, user_id, parent_id, content, likes)
                         VALUES (?, ?, ?, ?, ?)''',
                      (post_id, user_id, parent_id, content, (tpl_idx * 17) % 50))
            inserted_comment_ids[tpl_idx] = c.lastrowid
            comments_inserted += 1
        except Exception as e:
            print(f"  ! 评论插入失败: {content[:20]} - {e}")

    print(f"  评论: 新增 {comments_inserted} 条，已存在 {comments_skipped} 条")

    # ---------- 灌入行为日志 ----------
    behaviors_inserted = 0
    behaviors_skipped = 0
    for bh in EXTRA_BEHAVIORS:
        user_id, action_type, target_id, target_type = bh
        # 判重
        existed = c.execute(
            "SELECT id FROM behaviors WHERE user_id=? AND action_type=? AND target_id=? AND target_type=?",
            (user_id, action_type, target_id, target_type)).fetchone()
        if existed:
            behaviors_skipped += 1
            continue
        try:
            c.execute('''INSERT INTO behaviors
                         (user_id, action_type, target_id, target_type)
                         VALUES (?, ?, ?, ?)''', bh)
            behaviors_inserted += 1
        except Exception as e:
            print(f"  ! 行为插入失败: {bh} - {e}")

    print(f"  用户行为: 新增 {behaviors_inserted} 条，已存在 {behaviors_skipped} 条")

    conn.commit()
    return posts_inserted + comments_inserted + behaviors_inserted


# ========================================================
#  主入口
# ========================================================

def main():
    module = sys.argv[1] if len(sys.argv) > 1 else 'all'

    print("=" * 60)
    print(f"CultureFlow 数据扩充脚本 - 模块: {module}")
    print(f"数据库路径: {os.path.abspath(DATABASE)}")
    print("=" * 60)

    if not os.path.exists(DATABASE):
        print(f"❌ 数据库不存在: {DATABASE}")
        print("   请先在 backend 目录下运行 python app.py 初始化数据库")
        sys.exit(1)

    conn = sqlite3.connect(DATABASE)

    if module in ('cities', 'all'):
        print("\n>>> 同步 cities.json 到数据库 ...")
        seed_cities(conn)

    if module in ('timeline', 'all'):
        print("\n>>> 灌入时间线事件 ...")
        seed_timeline(conn)

    if module in ('archive', 'all'):
        print("\n>>> 灌入文化宝库 ...")
        seed_archive(conn)

    if module in ('posts', 'all'):
        print("\n>>> 扩充社区数据 ...")
        seed_posts(conn)

    # 统计汇总
    print("\n" + "=" * 60)
    print("数据库当前状态:")
    c = conn.cursor()
    for table in ['users', 'cities', 'posts', 'comments', 'favorites',
                  'behaviors', 'timeline_events', 'archive_items']:
        try:
            n = c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table:<20} {n} 条")
        except sqlite3.OperationalError:
            print(f"  {table:<20} (表不存在)")

    conn.close()
    print("=" * 60)
    print("✅ 完成")


if __name__ == '__main__':
    main()
