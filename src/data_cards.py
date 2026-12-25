# -*- coding: utf-8 -*-
"""Complete PPT + Syllabus grounded study cards, master dock data, and quiz extensions."""

CHAPTERS = [
    {"id": "ch1", "code": "CH1", "name": "现场总线控制网络", "weight": "10–15分", "desc": "IEC定义、结构对比、五大特点与优缺点、企业三层网与联结方式"},
    {"id": "ch2", "code": "CH2", "name": "数据通信系统基础", "weight": "约45分 · 核心", "desc": "软硬件、协议三要素、指标、编码波形、传输方式、差错控制与13分CRC计算"},
    {"id": "ch3", "code": "CH3", "name": "控制网络基础", "weight": "15–20分", "desc": "网络分类、星/环/总线拓扑、CSMA/CD与令牌控制、OSI七层与互联设备"},
    {"id": "ch4", "code": "CH4", "name": "CAN总线与典型网络", "weight": "13分设计核心", "desc": "CAN模型与仲裁、电平与4种帧、轿车三大子网与节点硬件原理图"},
    {"id": "ch5", "code": "CH5–6", "name": "分布式网络与实施", "weight": "10分分析支撑", "desc": "DCS集散4C、四级结构、三层分布式控制网络各层特点、设计五大原则"},
]

QTYPES = [
    {"id": "concept", "label": "概念题", "score": "5×3分"},
    {"id": "short", "label": "简述题", "score": "5×5分"},
    {"id": "essay", "label": "综述题", "score": "2×12分"},
    {"id": "calc", "label": "计算题", "score": "1×13分"},
    {"id": "design", "label": "设计题", "score": "1×13分"},
    {"id": "analysis", "label": "分析题", "score": "1×10分"},
]

CARDS = [
    # ===================== CH1 =====================
    {
        "id": "ch1-1",
        "ch": "ch1",
        "qtype": "concept",
        "source": "ppt",
        "freq": "必考",
        "title": "现场总线（IEC定义）、现场总线系统与控制网络",
        "ref": "CH1 P6–P9 · 概念必背",
        "mindChips": ["双向串行多节点数字", "全分布控制系统", "公开规范协议"],
        "points": [
            "<strong>现场总线（IEC标准定义）</strong>：应用于生产现场，在现场设备之间、现场设备与控制装置之间实现<span class=\"kw\">双向</span>、<span class=\"kw\">串行</span>、<span class=\"kw\">多节点</span>、<span class=\"kw\">数字通信</span>的技术。",
            "<strong>现场总线系统</strong>：以测控设备为节点、双绞线等为纽带，按<span class=\"kw\">公开规范通信协议</span>实现数字传输与信息交换；既是开放的<span class=\"kw\">数据通信系统、网络系统</span>，又是<span class=\"kw\">全分布控制系统</span>。",
            "<strong>控制网络</strong>：将分散在生产现场、具有数字通信功能的测控仪表作为<span class=\"kw\">网络节点</span>，采用公开规范协议、以现场总线为纽带，连接成相互沟通信息、共同完成自控任务的<span class=\"kw\">网络系统与控制系统</span>。",
        ],
        "detail": (
            "<p><strong>核心关键词扣分点</strong>：IEC 定义必须答全四个定语——<b>双向、串行、多节点、数字通信</b>（漏掉“串行”或“多节点”容易扣分）。</p>"
            "<p><strong>双重属性</strong>：现场总线控制系统（FCS）不仅是一条通信线，它把传统集中的控制功能彻底下放到现场智能仪表，因此同时具备<b>开放式数据通信网络</b>与<b>全分布控制系统</b>双重身份（CH1 P7）。</p>"
            "<p><strong>连接对象</strong>：现场设备 ↔ 现场设备（横向自治协作）；现场设备 ↔ 控制装置（纵向监控调度）。</p>"
        ),
        "mnemonic": "四字诀「双串多数字」记 IEC 定义；记控制网络抓「现场仪表作节点 + 公开协议 + 双重系统」。",
    },
    {
        "id": "ch1-2",
        "ch": "ch1",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "现场总线控制系统 vs 传统 4~20mA 模拟控制系统的结构与成本对比",
        "ref": "CH1 P13–P17, P21 · 结构对比",
        "mindChips": ["控制/IO下放现场", "一对线多信号+供电", "省A/D与D/A", "总成本降43%"],
        "points": [
            "<strong>功能下放彻底分散</strong>：传统系统控制与 I/O 集中在控制室；现场总线将<span class=\"kw\">控制功能与 I/O 模块下放</span>到现场设备，不依赖控制室即可构成控制回路。",
            "<strong>布线与信号传输</strong>：传统采用一对一模拟连线，一对线只传一路 4~20mA 信号；现场总线<span class=\"kw\">一对电线连接多台设备</span>，同时传输<span class=\"kw\">运行参数、设备状态、故障信息</span>并可<span class=\"kw\">两线制供电</span>。",
            "<strong>省去模数转换</strong>：全数字化通信<span class=\"kw\">省去 A/D、D/A 转换</span>环节，避免了转换精度损失与信号衰减。",
            "<strong>工程成本对比（P21）</strong>：以传统 4~20mA 总成本为 100%（硬件 51% + 组装 27% + 工程 22%），PROFIBUS 现场总线仅需 <span class=\"kw\">57%</span>（硬件 23% + 组装 22% + 工程 12%），综合<span class=\"kw\">节省约 43%</span>。",
        ],
        "detail": (
            "<p><strong>传统模拟系统痛点</strong>：点对点海量电缆、配线架/端子柜庞大、单向模拟信号易受干扰、无法远程读取仪表自诊断状态。</p>"
            "<p><strong>现场总线系统突破</strong>：一条总线串联多台智能变送器与执行器，双向数字传输，控制回路可在现场独立闭环运行，显著减少安全栅、隔离器、I/O 卡件与电缆桥架。</p>"
        ),
        "mnemonic": "记对比三板斧：控制下放（不再全靠控制室）、一线多用（多设备+多信息+供电）、省钱省转（省A/D与D/A、总成本降43%）。",
        "visual": {"type": "svg", "ids": [0], "title": "图 1-1 传统一对一模拟系统 vs 现场总线系统结构与成本对比（CH1 P16–17, P21）"},
    },
    {
        "id": "ch1-3",
        "ch": "ch1",
        "qtype": "essay",
        "source": "ppt",
        "freq": "必考",
        "title": "现场总线控制系统的五大技术特点与五大优势",
        "ref": "CH1 P18–P20 · 12分综述高频",
        "mindChips": ["开放性", "互操作/互用", "智能自治", "高度分散", "环境适应", "五大优势"],
        "points": [
            "<strong>特点① 系统开放性</strong>：遵循<span class=\"kw\">公开、规范</span>的通信协议，相关标准透明，不同厂商设备只要符合同一标准即可接入互联。",
            "<strong>特点② 互可操作性与互用性</strong>：不同厂家的同类/异类设备之间可<span class=\"kw\">相互通信、协同工作</span>（互操作），且同类性能设备可<span class=\"kw\">直接互换替代</span>（互用）。",
            "<strong>特点③ 现场设备智能化与功能自治性</strong>：现场仪表内置微处理器，集<span class=\"kw\">传感测量、补偿计算、工程量处理与控制</span>于一体，能独立完成基本控制与自诊断。",
            "<strong>特点④ 系统结构高度分散性</strong>：彻底打破集中式控制室瓶颈，构成<span class=\"kw\">全分布式控制架构</span>，单点故障不易波及全局，可靠性大幅提高。",
            "<strong>特点⑤ 对现场环境的适应性</strong>：支持双绞线/同轴/光缆/无线等多种介质，<span class=\"kw\">抗干扰能力强</span>，支持<span class=\"kw\">两线制供电与通信</span>，满足<span class=\"kw\">本质安全防爆</span>要求。",
            "<strong>五大优势（P20）</strong>：① <span class=\"kw\">节省硬件数量与投资</span>；② <span class=\"kw\">节省安装费用</span>；③ <span class=\"kw\">节省维护开销</span>；④ <span class=\"kw\">用户具有系统集成主动权</span>；⑤ <span class=\"kw\">提高系统准确性与可靠性</span>。",
        ],
        "detail": (
            "<p><strong>12分综述题高分模板</strong>：先写 IEC 现场总线定义（2分）→ 展开五大技术特点并每点补一句解释（5分）→ 列出五大优势（3分）→ 补写劣势（延迟/丢包/乱序破坏确定性，2分），逻辑闭环直接拿满分！</p>"
            "<p><strong>辨析</strong>：<b>互操作性</b>强调不同厂家设备能联网协作；<b>互用性</b>要求更高，强调同类设备坏了可以直接换另一厂家的同功能产品而无需大改组态。</p>"
        ),
        "mnemonic": "特点口诀「开互智分适」（开放、互操作互用、智能自治、高度分散、适应现场）；优势口诀「三省一主一提高」（省硬件/安装/维护、集成主动权、提准提可靠）。",
    },
    {
        "id": "ch1-4",
        "ch": "ch1",
        "qtype": "short",
        "source": "ppt",
        "freq": "常考",
        "title": "现场总线控制系统的劣势与局限性",
        "ref": "CH1 P22 · 简述/综述补全",
        "mindChips": ["传输延迟", "瞬时错误", "数据包丢失", "次序不一致", "破坏确定性"],
        "points": [
            "<strong>网络传输固有缺陷</strong>：由于引入共享通信网络，存在<span class=\"kw\">传输延迟</span>、<span class=\"kw\">瞬时错误</span>、<span class=\"kw\">数据包丢失</span>以及<span class=\"kw\">发送与到达次序不一致</span>等问题。",
            "<strong>破坏系统确定性</strong>：上述随机网络效应会<span class=\"kw\">破坏传统控制系统的确定性</span>（实时采样与控制周期不再严格恒定）。",
            "<strong>分析与综合复杂化</strong>：导致控制系统的稳定性<span class=\"kw\">分析与控制器综合设计变得更加复杂</span>，对实时调度与容错算法提出更高要求。",
        ],
        "detail": (
            "<p>传统点对点模拟控制虽然布线繁琐，但信号几乎零延迟且通道独占，具备严格的确定性。引入总线后，多个节点共享同一信道并经历排队、冲突重传或介质干扰，延迟和丢包成为网络控制系统（NCS）必须攻克的核心难题。</p>"
        ),
        "mnemonic": "四大毛病「延错丢乱」（延迟、瞬时错、丢包、乱序）→ 两大后果「破确定、增复杂」。",
    },
    {
        "id": "ch1-5",
        "ch": "ch1",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "企业网络三层次（ERP/MES/FCS）与现场总线联结上层网的 3 种方式",
        "ref": "CH1 P24, P28–P29 · 简述+图示",
        "mindChips": ["ERP/MES/FCS", "专用网关", "PCI双网卡", "嵌入式Web服务器"],
        "points": [
            "<strong>企业网络三层次（P24）</strong>：自顶向下依次为 <span class=\"kw\">ERP</span>（企业资源计划层/信息管理）、<span class=\"kw\">MES</span>（制造执行系统层/生产调度监控）、<span class=\"kw\">FCS</span>（现场总线控制系统层/底层测控执行）。",
            "<strong>联结方式① 专用网关/接口设备</strong>：通过专用<span class=\"kw\">网关</span>（异构协议转换）或网桥实现现场总线网段与上层以太网的数据互通。",
            "<strong>联结方式② PC 机 PCI 插槽双网卡</strong>：在上位机/监控机同时插入<span class=\"kw\">现场总线网卡与以太网卡</span>，由计算机软件完成两网协议转发与集成。",
            "<strong>联结方式③ 置入 Web 服务器</strong>：将微型 <span class=\"kw\">Web 服务器直接置入 PLC 或现场设备</span>，上层终端可通过浏览器与标准 TCP/IP 直接访问底层测控数据。",
        ],
        "detail": (
            "<p><strong>同构 vs 异构联结提示（CH1 P29 & CH3_2 P8）</strong>：相同类型的现场总线网段扩展使用<b>中继器</b>（物理层）或<b>网桥</b>（数据链路层）；现场总线与上层工业以太网属于不同协议体系（异构网络），必须使用<b>网关</b>进行协议转换。</p>"
        ),
        "mnemonic": "企业三层「E-M-F」（ERP→MES→FCS）；连上层三招「外挂网关、主机插双卡、设备嵌Web」。",
        "visual": {"type": "svg", "ids": [16], "title": "图 1-2 通过网关（异构）与网桥（同构）连接控制网段与上层以太网（CH1 P29）"},
    },
    {
        "id": "ch1-6",
        "ch": "ch1",
        "qtype": "concept",
        "source": "note",
        "freq": "补充",
        "title": "【增量核对】CH1 成本拆解数字与“控制网络”易漏定语",
        "ref": "CH1 P9, P21 · 笔记增量核对",
        "mindChips": ["51/27/22 vs 23/22/12", "节省43%", "互操作≠互用"],
        "points": [
            "<strong>成本细项对照</strong>：传统 4~20mA 总成本 100%（硬件 <span class=\"diff-kw\">51%</span> + 组装 <span class=\"diff-kw\">27%</span> + 工程 <span class=\"diff-kw\">22%</span>）；PROFIBUS 总成本 <span class=\"diff-kw\">57%</span>（硬件 <span class=\"diff-kw\">23%</span> + 组装 <span class=\"diff-kw\">22%</span> + 工程 <span class=\"diff-kw\">12%</span>），硬件成本降幅最大（过半）。",
            "<strong>易混区分</strong>：<span class=\"diff-kw\">互可操作性</span>＝不同厂家设备能连在同一网上协同通信；<span class=\"diff-kw\">互用性</span>＝不同厂家同类设备可直接替换使用。",
        ],
        "detail": "<p>答题时若在综述题中点出「硬件成本从 51% 降至 23%，总成本下降约 43%」，能明显提升阅卷印象分。</p>",
        "mnemonic": "硬件砍一半（51→23），工程省一半（22→12），总价打五七折！",
    },

    # ===================== CH2 =====================
    {
        "id": "ch2-1",
        "ch": "ch2",
        "qtype": "concept",
        "source": "ppt",
        "freq": "必考",
        "title": "数据通信系统的软硬件构成与单向传输模型",
        "ref": "CH2 P10–P12 · 概念/简述",
        "mindChips": ["硬件5部分", "软件2部分", "总线节点=收发器", "单向模型"],
        "points": [
            "<strong>硬件构成（5部分）</strong>：<span class=\"kw\">信源</span>（产生信息）、<span class=\"kw\">发送设备</span>（编码/调制）、<span class=\"kw\">信道/传输媒介</span>（含噪声干扰）、<span class=\"kw\">接收设备</span>（解码/解调）、<span class=\"kw\">信宿</span>（信息目的地）。",
            "<strong>现场总线节点特征</strong>：工业现场总线中的节点通常同时具备发送与接收能力，因此一般为<span class=\"kw\">收发器</span>（Transceiver）。",
            "<strong>软件构成（2部分）</strong>：<span class=\"kw\">传输报文</span>（承载有效数据与控制信息的帧/包）与<span class=\"kw\">通信协议</span>（双方共同遵守的通信规则）。",
        ],
        "detail": (
            "<p><strong>模型流向（CH2 P11 原图）</strong>：信源(源信息) → 发送设备(编码/调制为信号) → 传输媒介/信道(+干扰噪声) → 接收设备(解调/译码恢复信息) → 信宿。</p>"
            "<p>简述题若问“数据通信系统由哪几部分组成”，务必把<b>硬件 5 部分 + 软件 2 部分</b>全部写出，并点明噪声作用于传输信道。</p>"
        ),
        "mnemonic": "硬件五个字「源-发-道-收-宿」（信道旁加噪声），软件两件套「报文 + 协议」。",
        "visual": {"type": "svg", "ids": [1], "title": "图 2-1 数据通信系统单向传输模型（CH2 P11 原图）"},
    },
    {
        "id": "ch2-2",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "必考",
        "title": "传输介质的五大特性与通信协议三要素",
        "ref": "CH2 P14–P15 · 高频简述",
        "mindChips": ["介质5特性", "语法/语义/时序"],
        "points": [
            "<strong>传输介质五大特性（P14）</strong>：① <span class=\"kw\">物理特性</span>（材质/尺寸/接口）；② <span class=\"kw\">传输特性</span>（速率/带宽/衰减）；③ <span class=\"kw\">连通特性</span>（点对点/多点）；④ <span class=\"kw\">地理范围</span>（最大传输距离）；⑤ <span class=\"kw\">抗干扰性</span>（抗电磁干扰能力）。",
            "<strong>通信协议三要素——语法</strong>：规定数据与控制信息的<span class=\"kw\">结构、格式与顺序</span>（怎么排）。",
            "<strong>通信协议三要素——语义</strong>：解释位流中<span class=\"kw\">每一部分的具体含义</span>，以及需要发出何种控制与响应动作（什么意思）。",
            "<strong>通信协议三要素——时序</strong>：规定事件实现的顺序、数据的<span class=\"kw\">发送时间</span>与<span class=\"kw\">发送速率</span>匹配（什么时候发、发多快）。",
        ],
        "detail": (
            "<p><strong>高频考点提醒</strong>：协议三要素几乎年年出现在概念题或简述题中，必须准确写出<b>语法、语义、时序</b>三个名词及其括号内核心释义。</p>"
        ),
        "mnemonic": "介质五性「物传连地抗」；协议三要素「语法看格式，语义看含义，时序看时间与速率」。",
    },
    {
        "id": "ch2-3",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "必考",
        "title": "比特率、波特率、传输时间、协议效率与通信效率",
        "ref": "CH2 P17–P21 · 易混指标必背",
        "mindChips": ["Sb=(1/T)log2N", "C=B·log2N", "三段传输时间", "协议效率vs通信效率"],
        "points": [
            "<strong>比特率（数据传信率）</strong>：单位时间内传输的二进制位数，单位 <span class=\"kw\">bps</span>，公式 $S_b = (1/T)\\log_2 N$，衡量<span class=\"kw\">传送数据的能力</span>。",
            "<strong>波特率（调制速率/码元速率）</strong>：单位时间内传输的码元个数，单位 <span class=\"kw\">Baud</span>，衡量<span class=\"kw\">信道频宽需求</span>；二者换算关系 <span class=\"kw\">$C = B \\log_2 N$</span>（二进制 $N=2$ 时二者数值相等）。",
            "<strong>传输时间（总时延）</strong>：报文从源到宿的总时间 ＝ <span class=\"kw\">发送时间</span> ＋ <span class=\"kw\">传播时间</span> ＋ <span class=\"kw\">排队转发时间</span>。",
            "<strong>吞吐量与频带利用率</strong>：吞吐量指单位时间内网络成功传输的有效数据量；频带利用率指单位频带内的传输速率（单位 <span class=\"kw\">bps/Hz</span>）。",
            "<strong>协议效率</strong>：<span class=\"kw\">有效数据位 / 整个数据包总长度</span>；<span class=\"kw\">减少网络分层</span>（去掉冗余帧头帧尾）可提高协议效率。",
            "<strong>通信效率</strong>：<span class=\"kw\">数据帧实际传输时间 / 发送该报文所需的全部时间</span>（分母包含<span class=\"kw\">总线竞用或等待令牌的排队时间</span>）。",
        ],
        "detail": (
            "<p><strong>核心防混</strong>：<b>协议效率</b>看的是“空间/比特占比”（有效载荷 ÷ 整包长度）；<b>通信效率</b>看的是“时间占比”（真正传帧的时间 ÷ 含排队等待在内的总时间）。工业现场总线（如 CAN、PROFIBUS）通常精简 OSI 中间层（只留物理层、数据链路层和应用层），目的就是提高协议效率与实时性。</p>"
        ),
        "mnemonic": "波特看码元（频宽），比特看位数（传数）；协议效率算长度比，通信效率算时间比！",
    },
    {
        "id": "ch2-4",
        "ch": "ch2",
        "qtype": "concept",
        "source": "ppt",
        "freq": "高频",
        "title": "误码率、带宽（介质/信道）与香农信道容量公式",
        "ref": "CH2 P22–P27 · 概念与公式",
        "mindChips": ["Pe=Ne/N < 10^-6", "非越低越好", "介质带宽≥信号带宽", "C=W·log2(1+S/N)"],
        "points": [
            "<strong>误码率（$P_e$）</strong>：传输中出错码元数 $N_e$ 与总传输码元数 $N$ 之比，<span class=\"kw\">$P_e = N_e / N$（$N \\to \\infty$）</span>；计算机通信要求平均误码率 <span class=\"kw\">$< 10^{-6}$</span>。",
            "<strong>误码率工程权衡</strong>：误码率<span class=\"kw\">并非越低越好</span>，过低的要求会导致编解码与硬件设备极度复杂、系统造价飙升，只需满足应用需求即可。",
            "<strong>介质带宽与信道带宽</strong>：介质带宽是物理媒介允许通过的频率范围；信道带宽是信道所能传输的<span class=\"kw\">最高频率与最低频率之差</span>；若<span class=\"kw\">介质带宽 ＜ 信号有效带宽</span>，信号将发生严重<span class=\"kw\">失真</span>。",
            "<strong>香农（Shannon）信道容量公式</strong>：在有高斯白噪声干扰的信道中，极限信息传输速率 <span class=\"kw\">$C = W \\log_2(1 + S/N)$</span>（$W$ 为信道带宽 Hz，$S/N$ 为信噪比功率比）。",
        ],
        "detail": (
            "<p><strong>推论</strong>：要提高信道容量 $C$，可以通过展宽信道带宽 $W$ 或提高信噪比 $S/N$ 实现；但即便 $S/N$ 固定，带宽与信噪比之间也可按香农公式互相折中互换。</p>"
        ),
        "mnemonic": "误码小于十的负六、太低太贵没必要；带宽不够就失真；香农公式 C = W·log₂(1 + S/N)。",
    },
    {
        "id": "ch2-5",
        "ch": "ch2",
        "qtype": "essay",
        "source": "ppt",
        "freq": "必考",
        "title": "信号编码的定义、目的、四种编码形式与 PCM 三步骤",
        "ref": "CH2 P29–P48 · 简述/综述核心",
        "mindChips": ["数据→电信号", "数-数/模-数/数-模/模-模", "PCM采样量化编码", "Fs≥2Fmax"],
        "points": [
            "<strong>编码定义与目的</strong>：将待传输的原始数据信息（数字或模拟）转换为适合在特定传输介质中传送的<span class=\"kw\">电磁/电信号</span>，以提高抗干扰性、同步能力与频带利用率。",
            "<strong>形式① 数字数据 → 数字信号</strong>：使用数字发送器进行基带编码，典型方式有 <span class=\"kw\">NRZ（不归零）、RZ（归零）、曼彻斯特编码、差分曼彻斯特编码</span>。",
            "<strong>形式② 模拟数据 → 数字信号</strong>：使用编解码器（<span class=\"kw\">CODEC</span>），典型技术为 <span class=\"kw\">PCM（脉冲编码调制）</span>，包含三步：① <span class=\"kw\">采样</span>（奈奎斯特采样定理 $F_s \\ge 2F_{\\max}$）→ ② <span class=\"kw\">量化</span> → ③ <span class=\"kw\">编码</span>。",
            "<strong>形式③ 数字数据 → 模拟信号</strong>：使用调制解调器（<span class=\"kw\">Modem</span>），典型调制方式有 <span class=\"kw\">ASK（幅移键控）、FSK（频移键控）、PSK（相移键控）</span>、PAM、QAM。",
            "<strong>形式④ 模拟数据 → 模拟信号</strong>：利用高频载波进行幅调/频调/相调（如传统模拟电话、无线广播），实现频分复用与远距离传输。",
        ],
        "detail": (
            "<p><strong>四种形式对应器件速查</strong>：数→数（编码器）、模→数（CODEC / ADC）、数→模（Modem 调制解调器）、模→模（模拟调制器）。</p>"
            "<p><strong>奈奎斯特采样定理</strong>：为使采样后的离散信号能无失真恢复原模拟信号，采样频率 $F_s$ 必须至少是模拟信号最高频率 $F_{\\max}$ 的 2 倍，即 $F_s \\ge 2F_{\\max}$。</p>"
        ),
        "mnemonic": "四种编码按「输入→输出」配对记；PCM 三步「采-量-编」，采样牢记二倍频（Fs≥2Fmax）；数转模记三键控「ASK/FSK/PSK」。",
        "visual": {"type": "svg", "ids": [2], "title": "图 2-2 四种信号编码方式原版方框图（CH2 P30）"},
    },
    {
        "id": "ch2-6",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "数字-数字基带编码波形规则（NRZ / RZ / 曼彻斯特 / 差分曼彻斯特）",
        "ref": "CH2 P32–P38 · 波形交互必练",
        "mindChips": ["NRZ无自同步", "曼彻斯特1降0升", "差分始界跳=0不跳=1", "自带时钟同步"],
        "points": [
            "<strong>不归零码（NRZ）</strong>：高电平表 1、低电平表 0，整个位周期不回零；优点是频带利用率高，缺点是<span class=\"kw\">连续 0 或连续 1 时无跳变，难以提取位同步时钟</span>，且含直流分量。",
            "<strong>归零码（RZ）</strong>：每个位周期后半段回到零电平，便于提取时钟，但占用带宽加倍。",
            "<strong>曼彻斯特编码（P36）</strong>：每位<span class=\"kw\">正中间必有一次跳变</span>（兼具数据与时钟同步）：约定<span class=\"kw\">「1」＝高→低（下降沿）</span>，<span class=\"kw\">「0」＝低→高（上升沿）</span>。",
            "<strong>差分曼彻斯特编码（P38 波形）</strong>：每位中间必跳变仅用于时钟同步；数据由<span class=\"kw\">位开始边界是否跳变</span>决定：<span class=\"kw\">始界有跳变＝「0」</span>，<span class=\"kw\">始界无跳变＝「1」</span>（抗极性反转能力更强）。",
        ],
        "detail": (
            "<p><strong>工业应用优势</strong>：曼彻斯特与差分曼彻斯特编码均自带时钟同步信息（自同步）、无直流分量，广泛应用于以太网与现场总线物理层（如 FF H1、IEC 61158-2）；代价是调制速率（波特率）为比特率的 2 倍，所需带宽加倍。</p>"
        ),
        "mnemonic": "曼彻斯特「1降0升看中间」；差分曼彻斯特「中间只报时，开头跳是0、不跳是1」。",
        "visual": {"type": "lab", "labId": "lab-wave", "title": "🧪 交互式数字基带编码波形实验室（实时输入二进制序列对比 4 种波形）"},
    },
    {
        "id": "ch2-7",
        "ch": "ch2",
        "qtype": "concept",
        "source": "note",
        "freq": "补充",
        "title": "【勘误纠偏】CH2 P37 差分曼彻斯特文字印刷笔误核对",
        "ref": "CH2 P37–P38 · 重要笔误勘误",
        "mindChips": ["P37文字印错两遍1", "以P38波形图为准", "始界跳=0/不跳=1"],
        "points": [
            "<strong>PPT 原文笔误点</strong>：CH2 P37 文字说明中将差分曼彻斯特的“有跳变/无跳变”印刷笔误写成了两遍“表示 1”。",
            "<strong>权威波形核对（P38）</strong>：严格对照 CH2 P38 标准波形图，正确规则为：<span class=\"diff-kw\">位周期开始边界有跳变表示「0」</span>，<span class=\"diff-kw\">位周期开始边界无跳变表示「1」</span>，位周期中点始终跳变用于提供同步时钟。",
        ],
        "detail": "<p>考场上若考差分曼彻斯特画波形或写规则，请务必以 P38 标准波形为准（始界跳=0，不跳=1），不要被 P37 印刷笔误带偏。</p>",
        "mnemonic": "记住一句话防踩坑：差分开头「跳0不跳1」，中间永远跳！",
    },
    {
        "id": "ch2-8",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "串行传输 vs 并行传输结构与适用场景对比",
        "ref": "CH2 P62–P66 · 简述对比",
        "mindChips": ["并行多线近距高速", "串行单线远距抗扰", "现场总线用串行"],
        "points": [
            "<strong>并行传输</strong>：数据各位在<span class=\"kw\">多条并行信道上同时传输</span>（如 8 条线同时传 1 字节）；特点是<span class=\"kw\">传输速率快</span>，但线路成本高、线间串扰大、时钟偏斜严重，仅适用于<span class=\"kw\">短距离</span>（机箱/板内总线）。",
            "<strong>串行传输</strong>：数据各位在<span class=\"kw\">一条信道上按时间顺序逐位传输</span>；特点是<span class=\"kw\">布线简单、成本低、抗干扰强</span>，非常适合<span class=\"kw\">远距离通信与工业现场总线</span>。",
        ],
        "detail": (
            "<p>工业控制网络现场距离动辄几十米到几公里，并行电缆不仅造价极高，而且高频下的线间电容耦合与信号到达时间差（skew）会导致误码，因此现场总线清一色采用<b>串行数字通信</b>。</p>"
        ),
        "mnemonic": "并行「多线并跑、近快贵」，串行「单线排队、远省稳」。",
        "visual": {"type": "svg", "ids": [4], "title": "图 2-3 串行传输 vs 并行传输结构对比（CH2 P63–P64）"},
    },
    {
        "id": "ch2-9",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "同步/异步传输、三种同步方式与三种通信方向",
        "ref": "CH2 P67–P79 · 简述高频",
        "mindChips": ["异步起止位开销大", "同步成帧效率高", "位/字符/帧同步", "单工/半双工/全双工"],
        "points": [
            "<strong>异步传输（起止式）</strong>：以<span class=\"kw\">字符</span>为单位发送，每个字符前后加<span class=\"kw\">起始位和停止位</span>；收发端无需严格时钟同步、实现简单，但附加位多、<span class=\"kw\">传输效率较低</span>，适合低速短报文。",
            "<strong>同步传输</strong>：以<span class=\"kw\">数据块（帧）</span>为单位连续发送，帧首尾加同步字/标志位；<span class=\"kw\">传输效率高</span>，但需同步时钟机制、硬件较复杂，适合高速大数据量传输。",
            "<strong>三种同步方式（P72–P74）</strong>：① <span class=\"kw\">位同步</span>（逐位对齐）；② <span class=\"kw\">字符同步</span>（识别字符起止）；③ <span class=\"kw\">帧同步</span>（识别整帧边界，<span class=\"kw\">工业控制网络最常用</span>）。",
            "<strong>三种通信方向（P76–P79）</strong>：① <span class=\"kw\">单工</span>（单向固定，如广播）；② <span class=\"kw\">半双工</span>（双向交替，同一时刻只能单向，如对讲机/RS-485 两线制）；③ <span class=\"kw\">全双工</span>（双向同时收发，如电话/全双工以太网）。",
        ],
        "detail": (
            "<p><strong>考试易考细节</strong>：问“工业控制网络常用哪种同步方式”时，直接答<b>帧同步</b>（通过特定帧起始/结束标志实现整帧边界定界）。</p>"
        ),
        "mnemonic": "异步靠起止位（简单效率低），同步靠帧标志（高效靠时钟）；工业最爱帧同步；方向记「单向、轮流、同时」。",
    },
    {
        "id": "ch2-10",
        "ch": "ch2",
        "qtype": "concept",
        "source": "ppt",
        "freq": "常考",
        "title": "基带传输、载波传输、宽带传输与 ATM 异步转移模式",
        "ref": "CH2 P81–P85 · 概念辨析",
        "mindChips": ["基带直接传数字", "载波模拟调制", "宽带频分多信道", "ATM固定53B信元"],
        "points": [
            "<strong>基带传输</strong>：直接将<span class=\"kw\">未经调制的数字信号</span>送上信道传输，整个信道只传一路信号，设备简单成本低，适合中短距离（如以太网、大多数现场总线）。",
            "<strong>载波传输</strong>：将数字信号<span class=\"kw\">调制到高频模拟载波</span>上传输（如 ASK/FSK/PSK），适合远距离模拟信道。",
            "<strong>宽带传输</strong>：利用<span class=\"kw\">频分复用（FDM）</span>将宽频带信道划分为多个互不干扰的子信道，可同时传输数据、语音和视频信号。",
            "<strong>ATM（异步转移模式）</strong>：结合电路交换与分组交换优点的面向连接高速技术，以<span class=\"kw\">固定长度信元（53字节＝5B信头+48B载荷）</span>为单位传输。",
        ],
        "detail": "<p>概念题区分基带与宽带的核心：基带＝不调制、独占单信道；宽带＝模拟载波频分复用、多信道并行。</p>",
        "mnemonic": "基带直传占全道，载波调制走得远，宽带频分多路跑，ATM 切块 53 字节。",
    },
    {
        "id": "ch2-11",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "差错控制概念、差错产生原因（内因/外因）与三大差错类型",
        "ref": "CH2 P87–P91 · 简述必背",
        "mindChips": ["内因热噪声=随机错", "外因冲击噪声=突发错(主因)", "单比特/多比特/突发"],
        "points": [
            "<strong>差错控制三概念</strong>：<span class=\"kw\">差错控制</span>是检测并纠正传输错误的技术总称；<span class=\"kw\">差错检测</span>只发现错误（配合重传）；<span class=\"kw\">差错纠正</span>既发现错误又直接定位修复。",
            "<strong>差错内因（次要）</strong>：由系统内部<span class=\"kw\">随机热噪声</span>（及衰减、畸变、回音、串扰）引起，导致<span class=\"kw\">孤立的随机差错</span>，发生概率较少。",
            "<strong>差错外因（主要原因）</strong>：由外界电磁干扰、雷电、开关电弧等<span class=\"kw\">冲击噪声</span>引起，导致连续多位出错的<span class=\"kw\">突发差错</span>，是工业通信差错的<span class=\"kw\">最主要原因</span>。",
            "<strong>三大差错类型</strong>：① <span class=\"kw\">单比特错</span>（仅 1 位翻转）；② <span class=\"kw\">多比特/离散错</span>（非连续多位翻转）；③ <span class=\"kw\">突发错</span>（<span class=\"kw\">≥2 位连续</span>出错，突发长度指首尾错位间的总位数）。",
        ],
        "detail": (
            "<p><strong>高频踩分点</strong>：工业现场强电磁环境下的主要差错来源是<b>外部冲击噪声引起的突发差错</b>，而非热噪声！</p>"
        ),
        "mnemonic": "内热随机少，外冲突发多（工业头号敌人）；错分三种：单、散、突发（≥2连续位）。",
    },
    {
        "id": "ch2-12",
        "ch": "ch2",
        "qtype": "essay",
        "source": "ppt",
        "freq": "必考",
        "title": "差错控制两大类方法（分类树）与奇偶校验编码效率",
        "ref": "CH2 P92–P97 · 综述+公式",
        "mindChips": ["信息冗余:检错ARQ/纠错FEC", "方法冗余:回送/连发", "R=k/(k+r)", "垂直8/9·水平·纵横"],
        "points": [
            "<strong>第一大类：传输信息附加冗余</strong>：在有效数据后附加校验位，分为两支：① <span class=\"kw\">检错码 ＋ 自动重发请求（ARQ）</span>（如奇偶校验、CRC，出错则请求重发）；② <span class=\"kw\">纠错码 ＋ 前向纠错（FEC）</span>（如海明码，接收端直接纠正无需重发）。",
            "<strong>第二大类：传输方法附加冗余</strong>：不额外设计复杂校验码，靠机制冗余检错：① <span class=\"kw\">回送校验</span>（接收端原样发回由发送端核对）；② <span class=\"kw\">连续重复发送</span>（同报文连发多次比对）。",
            "<strong>编码效率定义</strong>：信息位长 $k$ 与码字总长 $n=k+r$ 之比，即 <span class=\"kw\">$R = k/n = k/(k+r)$</span>。",
            "<strong>三种奇偶校验效率</strong>：① 8位垂直奇偶校验 <span class=\"kw\">$R = 8/9$</span>（仅能检奇数位错）；② 水平奇偶校验 <span class=\"kw\">$R = q/(q+1)$</span>；③ 纵横（行列）奇偶校验 <span class=\"kw\">$R = pq/[(p+1)(q+1)]$</span>（可检更多突发错且可纠正单比特错）。",
        ],
        "detail": (
            "<p><strong>ARQ vs FEC 对比</strong>：ARQ（如 CRC+重传）译码简单、编码效率高，适合双向信道（工业总线最常用）；FEC（如海明码）无需反向信道与重传延迟，适合单向/极高时延信道，但冗余开销较大。</p>"
        ),
        "mnemonic": "差错两棵树：「信息加冗余（检错ARQ / 纠错FEC）」和「方法加冗余（回送 / 连发）」；编码效率 R = 有效 ÷ 总长。",
        "visual": {"type": "svg", "ids": [5], "title": "图 2-4 差错控制方法分类树（完整还原自 CH2 P92）"},
    },
    {
        "id": "ch2-13",
        "ch": "ch2",
        "qtype": "short",
        "source": "ppt",
        "freq": "必考",
        "title": "循环冗余码（CRC）原理、三条检错能力与 CRC vs FCS 区别",
        "ref": "CH2 P108–P120 · 简述高频",
        "mindChips": ["模2除法无借位", "3条检错能力", "CRC是算法/FCS是校验码"],
        "points": [
            "<strong>CRC 基本原理</strong>：将待发 $k$ 位信息 $M$ 左移 $n$ 位（后补 $n$ 个 0），用双方约定的 $n+1$ 位生成多项式 $P$ 做<span class=\"kw\">模 2 除法（按位异或，无借位）</span>，将所得 <span class=\"kw\">$n$ 位余数 $R$</span> 拼在 $M$ 后发送；接收端用同一 $P$ 除收到码字，余数为 0 判无错。",
            "<strong>CRC 强大的检错能力（3条必背）</strong>：① 检出<span class=\"kw\">所有奇数位错</span>（含单比特错）；② 检出<span class=\"kw\">所有双比特错</span>；③ 检出<span class=\"kw\">所有长度 ≤ 校验位长度 $n$ 的突发错</span>（对更长突发错也有极高检出率）。",
            "<strong>CRC 与 FCS 的区别（P120）</strong>：<span class=\"kw\">CRC</span> 是一种<span class=\"kw\">检错方法/计算算法</span>；<span class=\"kw\">FCS（帧检验序列）</span>是添加到数据帧尾部的<span class=\"kw\">具体冗余校验码字段</span>；CRC 是生成 FCS 最常用的方法，但 FCS 并非只能由 CRC 生成。",
        ],
        "detail": (
            "<p><strong>概念辨析</strong>：常考辨析题“CRC 和 FCS 是一回事吗？”——答：不是！CRC 是检错技术/算法，FCS 是帧尾附加的冗余码本身；CRC 可用来产生 FCS，但产生 FCS 也可以用校验和等其他方法。</p>"
        ),
        "mnemonic": "CRC 检错三绝技「全奇、全双、≤n突发」；辨析记「CRC是方法，FCS是尾巴上的码」。",
    },
    {
        "id": "ch2-14",
        "ch": "ch2",
        "qtype": "calc",
        "source": "ppt",
        "freq": "必考",
        "title": "【13分必考计算】CRC 模2除法完整步骤与 PPT 两道原题",
        "ref": "CH2 P110–P111, P118 · 13分压轴计算",
        "mindChips": ["余数必占n位高位补0", "模2减=异或XOR", "原题1:R=01110", "原题2:R=1110"],
        "points": [
            "<strong>第 1 步（多项式转位串 + 定阶补零）</strong>：由生成多项式 $G(x)$ 最高次幂确定校验位数 <span class=\"kw\">$r$</span>；按 $x^r \to x^0$ 列出系数得除数位串 $P$（<span class=\"kw\">缺项必补 0</span>，如 $x^4+x^3+x+1 \Rightarrow 11011$），在 $M$ 后补 <span class=\"kw\">$r$ 个 0</span> 得 $x^r M(x)$。",
            "<strong>第 2 步（对齐竖式模 2 除）</strong>：用 $x^r M(x)$ 模 2 除以 $P$，牢记<span class=\"kw\">「相同为 0，不同为 1，绝不借位」</span>；每步跳过前导 0，从被除数拉下后续位与 $P$ 对齐继续异或，直到拉完所有位。",
            "<strong>第 3 步（余数补位与拼装）</strong>：余数 $R$ 必须严格占满 <span class=\"kw\">$n$ 位</span>（若不足 $n$ 位必须在<span class=\"kw\">高位补 0</span>！），最终发送码字 <span class=\"kw\">$T = M \\| R$</span>。",
            "<strong>PPT 原题 1（P110–111，高位补0陷阱！）</strong>：$M=1010001101$，$P=110101$（$n=5$）⇒ 商 $Q=1101010110$，余数 <span class=\"kw\">$R=01110$</span>（注意前导 0），发送码字 $T=1010001101\\mathbf{01110}$。",
            "<strong>PPT 原题 2（P118）</strong>：$M=1101011011$，$P=10011$（$n=4$）⇒ 商 $Q=1100001010$，余数 <span class=\"kw\">$R=1110$</span>，发送码字 $T=1101011011\\mathbf{1110}$。",
        ],
        "detail": (
            "<p><strong>13分阅卷评分警告（来自纯考点）</strong>：考试<b>必须完整写出每一步模 2 除法竖式过程、余数 $R$ 以及最终发送码字 $T$</b>，只写公式或直接猜答案无法拿到满分！</p>"
            "<p><strong>自检绝招</strong>：算完后用 $T$ 再除以 $P$ 做一次模 2 除法，若余数全为 0，说明 100% 正确！</p>"
        ),
        "mnemonic": "CRC 四步不丢分：定n补n零 → 首位1商1异或P、首位0商0 → 余数不满n位前补0 → 拼M+R写全竖式！",
        "visual": {"type": "lab", "labId": "lab-crc", "title": "🎬 交互式 CRC 规范竖式与动画逐步演示板（含例3-1 & PPT 原题 1/2，支持自动播放/单步讲解）"},
    },

    # ===================== CH3 =====================
    {
        "id": "ch3-1",
        "ch": "ch3",
        "qtype": "concept",
        "source": "ppt",
        "freq": "高频",
        "title": "控制网络的四种分类方式",
        "ref": "CH3_1 P28–P42 · 概念/简述",
        "mindChips": ["分布范围LAN/MAN/WAN", "电路/报文/分组交换", "公用/专用", "星/树/环/总线拓扑"],
        "points": [
            "<strong>按地理分布范围</strong>：局域网（<span class=\"kw\">LAN</span>）、城域网（<span class=\"kw\">MAN</span>）、广域网（<span class=\"kw\">WAN</span>）、因特网（<span class=\"kw\">INT</span>）。",
            "<strong>按数据交换功能</strong>：<span class=\"kw\">电路交换</span>（独占物理通路、实时但利用率低）、<span class=\"kw\">报文交换</span>（整报文存储转发）、<span class=\"kw\">分组交换</span>（切片存储转发、利用率高）。",
            "<strong>按网络使用者</strong>：<span class=\"kw\">公用网</span>（面向公众）与<span class=\"kw\">专用网</span>（特定行业/企业内部，工业控制网络属于专用网）。",
            "<strong>按网络拓扑结构</strong>：<span class=\"kw\">星型</span>、<span class=\"kw\">树型</span>、<span class=\"kw\">环型</span>、<span class=\"kw\">总线型</span>（及网状型）。",
        ],
        "detail": "<p>简述“控制网络如何分类”时，先列四个分类维度，再把每个维度下的子类写全即可稳拿满分。</p>",
        "mnemonic": "分类四维「范-交-用-拓」（范围、交换、使用者、拓扑）。",
    },
    {
        "id": "ch3-2",
        "ch": "ch3",
        "qtype": "essay",
        "source": "ppt",
        "freq": "必考",
        "title": "星型、环型、总线型三种典型网络拓扑的特点与优缺点对比",
        "ref": "CH3_1 P43–P56 · 简述/综述必背",
        "mindChips": ["星型:中心瓶颈", "环型:单向定长延但断环瘫痪", "总线型:省线易扩·现场最常用"],
        "points": [
            "<strong>星型拓扑</strong>：各节点独立连向<span class=\"kw\">中心节点</span>；<strong>优点</strong>：控制简单、单节点故障不影响全网、易于诊断与扩展；<strong>缺点</strong>：<span class=\"kw\">高度依赖中心节点</span>（中心故障全网瘫痪）、线缆消耗大。",
            "<strong>环型拓扑</strong>：各节点首尾相接成闭合单向环；<strong>优点</strong>：无路径选择、传播延迟固定、<span class=\"kw\">适合光纤</span>与令牌控制；<strong>缺点</strong>：<span class=\"kw\">任意一节点或链路断开即全环瘫痪</span>、增删节点需断网。",
            "<strong>总线型拓扑</strong>：所有节点挂接在一条公共干线（两端加终端匹配电阻）；<strong>优点</strong>：<span class=\"kw\">结构简单、布线最省、节点增删方便、无中心瓶颈</span>（现场总线最常用）；<strong>缺点</strong>：<span class=\"kw\">主干线故障波及全网</span>、需解决多节点<span class=\"kw\">介质访问冲突</span>、故障定位较难。",
        ],
        "detail": (
            "<p><strong>选型结论</strong>：工业现场总线（CAN、PROFIBUS-DP 等）普遍采用<b>总线型</b>（或衍生树型），因为现场仪表沿生产线分布，总线型最省电缆、最易在线增删节点。</p>"
        ),
        "mnemonic": "星型怕中心挂、费线好排查；环型怕断环、定延宜光纤；总线最省线易扩、怕主干断和撞车。",
        "visual": {"type": "svg", "ids": [6], "title": "图 3-1 星型、环型、总线型三种典型网络拓扑结构对比（CH3_1 P43–P56）"},
    },
    {
        "id": "ch3-3",
        "ch": "ch3",
        "qtype": "essay",
        "source": "ppt",
        "freq": "必考",
        "title": "随机介质访问控制：CSMA/CD 原理、冲突与三种退避算法",
        "ref": "CH3_1 P110–P117 · 12分综述高频",
        "mindChips": ["先听再讲·边听边讲", "冲突即停+随机退避", "不坚持/1-坚持/P-坚持"],
        "points": [
            "<strong>CSMA/CD 全称与核心思想</strong>：带冲突检测的载波监听多路访问，概括为<span class=\"kw\">「先听再讲、边听边讲、冲突即停、随机重发」</span>。",
            "<strong>冲突（碰撞）概念</strong>：由于信号在总线上传播存在时延，两个以上节点几乎同时监听到信道空闲并发送数据，信号在介质上叠加畸变导致帧损坏。",
            "<strong>算法① 不坚持（非坚持）CSMA</strong>：监听信道忙时<span class=\"kw\">不再继续监听</span>，直接等待一个<span class=\"kw\">随机时间</span>后再重新监听；优点是<span class=\"kw\">减少冲突</span>，缺点是信道可能出现空闲浪费、延迟增大。",
            "<strong>算法② 1-坚持 CSMA</strong>：监听信道忙时<span class=\"kw\">持续死盯监听</span>，一旦空闲立即以概率 1 发送；优点是<span class=\"kw\">信道利用率高、无空闲浪费</span>，缺点是多节点同时等待时<span class=\"kw\">冲突概率高</span>。",
            "<strong>算法③ P-坚持 CSMA</strong>：用于时隙信道，监听到空闲后以<span class=\"kw\">概率 $P$ 立即发送</span>，以<span class=\"kw\">概率 $1-P$ 推迟到下一时隙</span>再听；是前两者的<span class=\"kw\">折中方案</span>，兼顾冲突率与利用率。",
        ],
        "detail": (
            "<p><strong>实时性局限</strong>：CSMA/CD 属于<b>随机竞争型</b>访问控制，在网络轻载时响应很快，但在重载时冲突剧增、发送延迟不可预测（非确定性），因此传统以太网需配合交换机/实时协议或改用令牌/CAN仲裁才能满足硬实时控制需求。</p>"
        ),
        "mnemonic": "CSMA/CD 十六字真言「先听再讲、边听边讲、冲突即停、随机退避」；三算法「不坚持躺平随机等、1坚持死盯立刻发、P坚持掷骰折中发」。",
        "visual": {"type": "lab", "labId": "lab-csma", "title": "🧪 交互式 CSMA/CD 三种退避算法模拟器（一键对比不坚持 / 1-坚持 / P-坚持）"},
    },
    {
        "id": "ch3-4",
        "ch": "ch3",
        "qtype": "short",
        "source": "ppt",
        "freq": "高频",
        "title": "受控介质访问控制：令牌环、令牌传递总线与 TDM / STDM",
        "ref": "CH3_1 P118–P123 · 简述必背",
        "mindChips": ["令牌无冲突·确定性高", "令牌总线PS/NS逻辑环", "TDM固定时隙", "STDM动态按需"],
        "points": [
            "<strong>令牌环（Token Ring）</strong>：特殊控制帧「令牌」沿物理环依次传递，只有<span class=\"kw\">持有令牌的节点才有权发送数据</span>，发完释放令牌；特点是<span class=\"kw\">无冲突、最坏等待时间确定</span>，适合重载实时控制。",
            "<strong>令牌传递总线（Token Bus）</strong>：物理上是总线型，但通过每个节点保存<span class=\"kw\">前驱站地址（PS）与后继站地址（NS）</span>组成一个<span class=\"kw\">逻辑环</span>，令牌按逻辑地址顺序传递（如 PROFIBUS 主站间）。",
            "<strong>时分复用（TDM）</strong>：将信道时间划分为固定周期的帧，每个节点<span class=\"kw\">固定独占指定时隙</span>；实现简单、无冲突，但节点无数据时时隙闲置、<span class=\"kw\">利用率低</span>。",
            "<strong>统计时分复用（STDM）</strong>：按需<span class=\"kw\">动态分配时隙</span>（只给有数据的节点分时隙，并附地址标识），显著<span class=\"kw\">提高信道利用率</span>。",
        ],
        "detail": (
            "<p><strong>随机访问 vs 受控访问总结</strong>：CSMA/CD 轻载快、重载易撞车、无确定性；令牌与 TDM 属于受控访问，完全无冲突、最坏响应时间可计算，非常契合工业控制对<b>确定性实时通信</b>的要求。</p>"
        ),
        "mnemonic": "持令牌才发言、绝不撞车；令牌总线靠 PS/NS 拼逻辑环；TDM 死占坑，STDM 谁忙给谁用。",
        "visual": {"type": "lab", "labId": "lab-token-tdm", "title": "📊 受控访问图解：令牌环 / 令牌总线（PS·NS逻辑环）与 TDM vs STDM 对比"},
    },
    {
        "id": "ch3-5",
        "ch": "ch3",
        "qtype": "essay",
        "source": "note",
        "freq": "必考",
        "title": "【✍️ 笔记重点】OSI/RM 七层参考模型结构、功能与数据单元",
        "ref": "CH3_2 P17–P55 · 概念/简述/分析必背",
        "mindChips": ["物数网传会表应", "比特→帧→包→报文", "自底向上1~7层", "对等层虚拟通信"],
        "points": [
            "<strong>第 1 层 物理层</strong>：传输原始<span class=\"kw\">比特流</span>，规定机械、电气、功能与规程特性（接口、电平、编码）。",
            "<strong>第 2 层 数据链路层</strong>：将比特组装成<span class=\"kw\">帧</span>，负责相邻节点间的成帧、差错控制（CRC/FCS）、流量控制与介质访问控制（MAC/LLC）。",
            "<strong>第 3 层 网络层</strong>：传输<span class=\"kw\">数据包/分组</span>，负责逻辑寻址、路由选择与跨网段转发。",
            "<strong>第 4 层 传输层</strong>：提供<span class=\"kw\">端到端</span>的可靠（或不可靠）报文传输，负责分段重组、端口复用与拥塞控制。",
            "<strong>第 5 层 会话层</strong>：建立、管理与终止通信双方的<span class=\"kw\">会话连接</span>，提供同步检查点。",
            "<strong>第 6 层 表示层</strong>：处理数据语法与表示形式，负责<span class=\"kw\">格式转换/翻译、数据加密解密、压缩解压</span>。",
            "<strong>第 7 层 应用层</strong>：直接面向用户与应用程序提供<span class=\"kw\">网络服务接口</span>（如 HTTP、工业应用层协议）。",
        ],
        "detail": (
            "<p><strong>通信封装规律（CH3_2 P18）</strong>：发送端自顶向下（L7→L1）逐层加帧头（链路层还加帧尾 FCS）封装；经物理介质传到接收端后自底向上（L1→L7）逐层拆封；中间节点（中继器/网桥/路由器）仅处理到其对应的最高层次即可转发。</p>"
            "<p><strong>现场总线精简原则</strong>：为了满足工业实时性与提高协议效率，多数现场总线（如 CAN、PROFIBUS）简化了 OSI 模型，通常仅保留<b>物理层、数据链路层和应用层</b>（省略 L3–L6）。</p>"
        ),
        "mnemonic": "自底向上七字诀「物数网传会表应」；低三层数据单元「比特→帧→包」；高三层口诀「会话管连接、表示管翻加压、应用对用户」。",
        "visual": {"type": "combo", "svgIds": [7], "labId": "lab-osi", "title": "图 3-2 OSI/RM 七层通信模型（CH3_2 P18）+ 交互式七层与设备探针"},
    },
    {
        "id": "ch3-6",
        "ch": "ch3",
        "qtype": "short",
        "source": "note",
        "freq": "必考",
        "title": "【✍️ 笔记重点】网络互联设备归层对照与同构/异构互联原则",
        "ref": "CH3_2 P8, P56–P71 · 极高频简述/分析",
        "mindChips": ["L1中继器", "L2网桥/交换机/网卡", "L3路由器", "L3~L7网关(异构)"],
        "points": [
            "<strong>物理层（L1）设备——中继器</strong>：对衰减的物理信号进行<span class=\"kw\">放大与整形再生</span>，用于延长同类型网段距离，不识别帧与地址。",
            "<strong>数据链路层（L2）设备——网桥 / 交换机 / 网卡</strong>：按 <span class=\"kw\">MAC 物理地址</span>过滤与转发数据帧，隔离冲突域（注：CH3_2 P60 PPT 中将<span class=\"diff-kw\">集线器</span>亦归入二层设备表格，考试按教材/PPT口吻可备注）。",
            "<strong>网络层（L3）设备——路由器 / 三层交换机</strong>：按 <span class=\"kw\">IP 逻辑地址</span>进行路由选择与跨网段分组转发，隔离广播域。",
            "<strong>高层（L3–L7）设备——网关</strong>：又称<span class=\"kw\">网间协议转换器</span>，用于连接<span class=\"kw\">不同协议体系的异构网络</span>（如 CAN/PROFIBUS 总线 ↔ 上层工业以太网）。",
            "<strong>同构 vs 异构选型原则（CH3_2 P8）</strong>：相同类型总线网段扩展用<span class=\"kw\">中继器或网桥</span>；不同类型网络互联必须使用<span class=\"kw\">网关</span>。",
        ],
        "detail": (
            "<p><strong>网络分析题常考场景</strong>：题目给出一个工厂两段同类现场总线延长距离→答<b>中继器/网桥</b>；若要把底层 CAN 或 PROFIBUS 连到车间监控以太网→答<b>网关（协议转换器）</b>！</p>"
        ),
        "mnemonic": "一层中继放信号，二层网桥交换看 MAC，三层路由选路径，高层网关连异构！",
    },

    # ===================== CH4 =====================
    {
        "id": "ch4-1",
        "ch": "ch4",
        "qtype": "short",
        "source": "ppt",
        "freq": "必考",
        "title": "CAN 总线核心特性、通信参考模型与非破坏性优先级仲裁",
        "ref": "CH4 P6–P16 · 简述/分析核心",
        "mindChips": ["只定L1+L2(LLC+MAC)", "废站地址改11/29位ID", "非破坏性仲裁", "≤134μs"],
        "points": [
            "<strong>CAN 参考模型（P11）</strong>：精简 OSI 模型，仅定义<span class=\"kw\">物理层</span>与<span class=\"kw\">数据链路层（含 LLC 逻辑链路控制 + MAC 介质访问控制）</span>，上层由用户/高层协议（如 CANopen、DeviceNet）定义。",
            "<strong>废除站地址机制</strong>：传统总线按节点地址寻址，CAN <span class=\"kw\">废除了站地址编码</span>，改用 <span class=\"kw\">11 位（标准帧）或 29 位（扩展帧）数据块标识符（ID）</span>标识报文内容与优先级，支持多主广播与灵活增删节点。",
            "<strong>非破坏性逐位优先级仲裁</strong>：多个节点同时发送时，边发边回读总线电平；利用<span class=\"kw\">显性位（0）覆盖隐性位（1）</span>的“线与”特性，<span class=\"kw\">ID 数值越小优先级越高</span>，低优先级节点自动退出监听，高优先级帧<span class=\"kw\">零损毁、无重传延迟</span>继续发送。",
            "<strong>高实时响应</strong>：最高优先级报文在 1 Mbps 速率下获得总线访问的最长延迟 <span class=\"kw\">≤ 134 μs</span>，并具完善错误检测与自动关闭故障节点功能。",
        ],
        "detail": (
            "<p><strong>为什么叫“非破坏性”仲裁？</strong>对比以太网 CSMA/CD：以太网两节点同时发会撞毁双方数据帧，必须都停下来退避重发；而 CAN 仲裁期间，发 0（显性）的节点直接盖过发 1（隐性）的节点，发 1 的节点立刻闭嘴转为接收，发 0 的高优先级帧完好无损继续传送！</p>"
        ),
        "mnemonic": "CAN 精简只两层（物+链），废站址用 ID；显0盖隐1、ID小优先，高优帧不撞毁（≤134μs）。",
        "visual": {"type": "svg", "ids": [8], "title": "图 4-1 CAN 通信参考模型（还原自 CH4 P11）"},
    },
    {
        "id": "ch4-2",
        "ch": "ch4",
        "qtype": "concept",
        "source": "ppt",
        "freq": "高频",
        "title": "CAN 显性/隐性差分电平、120Ω终端电阻与四种报文帧",
        "ref": "CH4 P10–P16 · 概念/填图必背",
        "mindChips": ["显性0:3.5V/1.5V", "隐性1:2.5V/2.5V", "两端120Ω", "数据/远程/出错/超载帧"],
        "points": [
            "<strong>差分信号抗干扰电平</strong>：双绞线 CAN_H 与 CAN_L 传输差分电压：<span class=\"kw\">显性位「0」</span>时 $V_{\\text{CANH}} \\approx 3.5\\text{V},\\; V_{\\text{CANL}} \\approx 1.5\\text{V}$（压差 2V）；<span class=\"kw\">隐性位「1」</span>时两者均为 <span class=\"kw\">$2.5\\text{V}$</span>（压差 0V）。",
            "<strong>终端匹配电阻</strong>：CAN 总线干线<span class=\"kw\">两端必须各接一个 $120\\,\\Omega$ 终端电阻</span>，用于消除高频信号反射、吸收反射波并确保隐性状态电平回稳。",
            "<strong>四种报文帧类型</strong>：① <span class=\"kw\">数据帧</span>（7个域，携带 0~8 字节数据，发送节点主动传数）；② <span class=\"kw\">远程帧</span>（6个域，无数据场，用于请求他节点发送同 ID 数据帧）；③ <span class=\"kw\">出错帧</span>（任意节点检测到错误时广播通知全网）；④ <span class=\"kw\">超载帧</span>（在相邻数据/远程帧之间提供额外延迟）。",
        ],
        "detail": (
            "<p><strong>数据帧 7 个域</strong>：帧起始（SOF）→ 仲裁场（ID+RTR）→ 控制场（DLC）→ 数据场（0~8B）→ CRC 场 → 应答场（ACK）→ 帧结束（EOF）。远程帧去掉数据场即为 6 个域（且 RTR 位为隐性 1）。</p>"
        ),
        "mnemonic": "显0有压差（3.5/1.5），隐1平着走（2.5/2.5）；总线两头挂120Ω；四帧「数7远6错与超」。",
    },
    {
        "id": "ch4-3",
        "ch": "ch4",
        "qtype": "design",
        "source": "ppt",
        "freq": "必考",
        "title": "【13分设计必背】轿车 CAN 控制系统总拓扑与三大子网",
        "ref": "CH4 P75–P78 · 典型设计画图核心",
        "mindChips": ["中央ECU(带网关)", "高速动力CAN", "中低速车身CAN", "低速娱乐CAN"],
        "points": [
            "<strong>总拓扑核心（P75）</strong>：以<span class=\"kw\">中央控制器（ECU，内置网关）</span>为枢纽，分速率隔离并互联三大独立 CAN 子网，避免低优先级影音流量阻塞高实时动力安全控制。",
            "<strong>高速 CAN — 动力系统（P78）</strong>：高实时性（如 500 kbps~1 Mbps），挂接<span class=\"kw\">发动机控制、自动变速器、ABS 防抱死、安全气囊、ESP/巡航</span>等关键安全动力节点。",
            "<strong>中低速 CAN — 车身系统（P77）</strong>：挂接<span class=\"kw\">四门车窗/门锁、前后灯光、电动座椅、车顶天窗、自动空调、组合仪表</span>等舒适控制节点。",
            "<strong>低速 CAN — 娱乐信息系统（P76）</strong>：挂接<span class=\"kw\">车载音响、导航/显示屏、电话/蓝牙、多媒体主机</span>等影音交互节点。",
        ],
        "detail": (
            "<p><strong>13分设计题答题纪律（来自纯考点）</strong>：看清题干要求画哪一张图！若考“轿车控制系统总体网络结构”，准确画出<b>中央控制器(网关) + 三条不同速率总线 + 每条总线标注 120Ω 终端电阻及代表节点</b>，切勿胡乱把所有无关图纸全堆上去！</p>"
        ),
        "mnemonic": "轿车 CAN 一核三网：「中央网关领三线，高速动力保安全，中速车身管窗灯，低速娱乐放影音，线头别忘120Ω」。",
        "visual": {"type": "car-gallery", "svgIds": [9, 10, 11, 12], "labId": "lab-car", "title": "图 4-2 轿车 CAN 总拓扑与三大子网原图（CH4 P75–78）+ 车内信号流交互模拟"},
    },
    {
        "id": "ch4-4",
        "ch": "ch4",
        "qtype": "design",
        "source": "ppt",
        "freq": "必考",
        "title": "【13分设计必背】CAN 网络节点硬件原理图与前/后灯光（车门）节点结构",
        "ref": "CH4 P79–P81 · 硬件原理图必画",
        "mindChips": ["微控制器MCU", "CAN控制器", "光耦隔离", "CAN收发器", "120Ω双绞线"],
        "points": [
            "<strong>通用 CAN 节点核心链路（P81）</strong>：<span class=\"kw\">传感器/开关输入 → 微控制器（MCU/CPU） ↔ CAN 控制器 ↔ 光电隔离器（抗干扰） ↔ CAN 收发器 ↔ 双绞线（CAN_H / CAN_L，两端120Ω）</span>。",
            "<strong>前灯光 / 后灯光节点结构（P79–P80）</strong>：左端接 CAN 总线（收发器 + CAN 控制器 + MCU），右端通过<span class=\"kw\">驱动电路/功率开关</span>控制远光灯、近光灯、转向灯、雾灯（后灯光为刹车灯、倒车灯、尾灯、牌照灯），并带故障检测反馈。",
            "<strong>举一反三画“车门节点”</strong>：若设计题考车门控制节点结构，只需将右侧灯光驱动替换为<span class=\"kw\">车窗升降电机、中控门锁执行器、后视镜调节电机及按键开关输入</span>，左侧 CAN 通信链路完全一致！",
        ],
        "detail": (
            "<p><strong>高分画图细节</strong>：在 CAN 控制器与 CAN 收发器之间画上<b>光电隔离器</b>（以及独立电源隔离），在总线两线间标出 <b>CAN_H / CAN_L</b>，能瞬间体现工程严谨度。</p>"
        ),
        "mnemonic": "CAN 节点五件套从总线往里数：「双绞线 → 收发器 → 光耦隔离 → CAN控制器 → MCU → 驱动/传感器」。",
        "visual": {"type": "svg", "ids": [13, 14], "title": "图 4-3A/B CAN 节点通用硬件原理图 & 前/后灯光节点结构图（CH4 P79–P81）"},
    },
    {
        "id": "ch4-5",
        "ch": "ch4",
        "qtype": "design",
        "source": "ppt",
        "freq": "高频",
        "title": "【13分设计常考】CAN 远程测控网络与 CAN-LIN 车门下层网络",
        "ref": "CH4 P31, P33–P34 · 远程与子网结构",
        "mindChips": ["现场CAN测控节点", "网关/以太网/Internet", "远程监控中心", "CAN-LIN主从降本"],
        "points": [
            "<strong>CAN 远程测控网络结构（P31）</strong>：底层多个现场 <span class=\"kw\">CAN 智能测控节点</span>挂接在 CAN 总线上，经 <span class=\"kw\">CAN-以太网网关/测控主机</span>接入局域网或 Internet，实现远程监控中心的实时数据采集与反向控制。",
            "<strong>CAN-LIN 混合子网（P33–P34）</strong>：在车门等对速率要求不高的局部区域，采用<span class=\"kw\">单主多从、单线低成本的 LIN 总线</span>作为 CAN 的下层子网，车门主控节点充当 <span class=\"kw\">CAN-LIN 网关</span>，大幅降低线束重量与成本。",
        ],
        "detail": "<p>若设计题考“基于 CAN 总线的远程测控网络结构”，按三段式画出：底层现场 CAN 节点总线 → 协议转换网关/上位机 → 广域网/以太网与远程监控终端。</p>",
        "mnemonic": "远程测控三段跳「现场CAN → 网关 → 远程监控」；车门省线靠「CAN 主干 + LIN 支线」。",
        "visual": {"type": "svg", "ids": [15], "title": "图 4-3C CAN 总线上测控数据的远程监控网络结构图（CH4 P31）"},
    },
    {
        "id": "ch4-6",
        "ch": "ch4",
        "qtype": "concept",
        "source": "ppt",
        "freq": "常考",
        "title": "汽车网络 A / B / C / D 四类分级标准",
        "ref": "CH4 P64 · 概念速记",
        "mindChips": ["A类低速LIN", "B类中速车身CAN", "C类高速动力CAN", "D类多媒体光纤"],
        "points": [
            "<strong>A 类（低速，＜10~20 kbps）</strong>：面向传感器/执行器开关控制，典型代表 <span class=\"kw\">LIN 总线</span>（车窗、门锁、雨刷）。",
            "<strong>B 类（中速，10~125 kbps）</strong>：面向独立模块间信息共享与舒适控制，典型代表<span class=\"kw\">低速容错车身 CAN</span>（仪表、空调、灯光）。",
            "<strong>C 类（高速，125 kbps~1 Mbps）</strong>：面向硬实时闭环控制，典型代表<span class=\"kw\">高速动力 CAN</span>（发动机、ABS、ESP）。",
            "<strong>D 类（超高速，＞1 Mbps）</strong>：面向影音娱乐与宽带多媒体传输（如 MOST 光纤、车载以太网）。",
        ],
        "detail": "<p>分级依据主要是<b>通信速率与实时性要求</b>，从 A 到 D 速率逐级递增，成本也随之升高。</p>",
        "mnemonic": "A低LIN管小开关，B中车身管舒适，C高动力保安全，D超高速放影音。",
    },

    # ===================== CH5 & CH6 =====================
    {
        "id": "ch5-1",
        "ch": "ch5",
        "qtype": "concept",
        "source": "ppt",
        "freq": "常考",
        "title": "CCS（集中控制）、分散控制系统与 DCS（集散控制系统）",
        "ref": "CH5 P6–P9 · 分析题概念基础",
        "mindChips": ["CCS风险集中", "DCS=4C技术", "集中管理·分散控制"],
        "points": [
            "<strong>CCS（集中控制系统）</strong>：由单台中心计算机集中完成全部数据采集与控制计算，一旦主机故障全厂瘫痪，<span class=\"kw\">危险高度集中</span>。",
            "<strong>DCS（集散控制系统）</strong>：融合计算机（Computer）、控制（Control）、通信（Communication）、显示（CRT）的 <span class=\"kw\">4C 技术</span>，核心设计思想是<span class=\"kw\">「集中管理、分散控制」</span>。",
            "<strong>DCS 演进到 FCS</strong>：DCS 控制功能已分散到多台过程控制站，但现场仪表与控制站间仍多用模拟连线；FCS 进一步将控制下放到现场仪表，实现彻底全分布。",
        ],
        "detail": "<p>虽然 CH5 未单独列简答题，但在 10 分网络分析题中，常需要用「集中管理、分散控制」以及三层/四级网络分工思想来评析一套工业控制方案的合理性。</p>",
        "mnemonic": "DCS 八字真言「集中管理、分散控制」，四C支撑「算控通显」。",
    },
    {
        "id": "ch5-2",
        "ch": "ch5",
        "qtype": "analysis",
        "source": "ppt",
        "freq": "高频",
        "title": "DCS 典型四级结构（Mnet / Snet / Cnet / Fnet）与金字塔模型",
        "ref": "CH5 P10, P15 · 网络分析支撑",
        "mindChips": ["Mnet管理级", "Snet监控级", "Cnet控制级", "Fnet现场级"],
        "points": [
            "<strong>第 4 级：管理级（Mnet）</strong>：全厂生产经营决策、资源调度与 ERP 信息管理。",
            "<strong>第 3 级：监控级（Snet）</strong>：操作员站/工程师站集中监视、报警处理、历史趋势与组态优化。",
            "<strong>第 2 级：控制级（Cnet）</strong>：过程控制站/PLC 执行多回路实时闭环控制与联锁逻辑。",
            "<strong>第 1 级：现场级（Fnet）</strong>：现场传感器、变送器与执行机构直接面向生产工艺对象。",
        ],
        "detail": "<p>金字塔规律（P15）：自底向上，<b>数据吞吐量增大、覆盖范围变广，但实时性要求降低</b>；自顶向下，<b>实时性要求越来越严苛、单帧数据量精简短小</b>。</p>",
        "mnemonic": "四级从顶到底「管-监-控-现」（M-S-C-F），越往下越要快准稳，越往上越重海量数据！",
        "visual": {"type": "svg", "ids": [18], "title": "图 5-2 分布式控制系统（DCS）典型四级结构方框图（CH5 P10）"},
    },
    {
        "id": "ch5-3",
        "ch": "ch5",
        "qtype": "analysis",
        "source": "ppt",
        "freq": "必考",
        "title": "【10分分析核心】三层结构分布式工业控制网络各层特点",
        "ref": "CH5 P20–P23 · 10分综合分析必背",
        "mindChips": ["信息层:大数高速非硬实时", "控制层:高实时确定可重复", "现场层:智能容错经济耐恶劣"],
        "points": [
            "<strong>顶层 — 信息层（Ethernet / TCP/IP）</strong>：传输<span class=\"kw\">大数据量</span>（报表、视频、配方），要求<span class=\"kw\">高传输速率</span>，但对<span class=\"kw\">实时性要求不高</span>（允许秒级延迟）。",
            "<strong>中层 — 控制层（ControlNet / 工业实时网）</strong>：连接 PLC、控制器与操作站，要求<span class=\"kw\">较高速率、高实时性、确定性与可重复性</span>（保证控制周期严格可控）。",
            "<strong>底层 — 现场设备层（CAN / DeviceNet / PROFIBUS-DP 等）</strong>：连接现场传感器与执行器，对绝对速率<span class=\"kw\">不苛求</span>，但要求<span class=\"kw\">智能容错、经济可靠、易于增删节点</span>，并能<span class=\"kw\">适应高温/粉尘/强电磁等恶劣现场环境</span>。",
        ],
        "detail": (
            "<p><strong>10分网络分析题万能作答框架</strong>：① 划分层次（信息层/控制层/现场层）→ ② 指出各层网络协议与互联设备（同构用中继器/网桥，跨层异构用网关）→ ③ 结合每层的实时性、确定性、抗干扰与介质访问方式（CSMA/CD vs 令牌/CAN仲裁）评析方案优劣并给出改进建议！</p>"
        ),
        "mnemonic": "三层口诀：「信息层大快不急，控制层快准确定，现场层省钱耐造易增删」。",
        "visual": {"type": "svg", "ids": [17], "title": "图 5-1 三层结构分布式工业控制网络（CH5 P20–P23）"},
    },
    {
        "id": "ch5-4",
        "ch": "ch5",
        "qtype": "short",
        "source": "ppt",
        "freq": "补充",
        "title": "【CH6 补充参考】网络控制系统设计的五大基本原则",
        "ref": "CH6 P31 · 分析题收尾加分项",
        "mindChips": ["安全可靠", "操作维护方便", "实时性强", "通用性好", "经济效益高"],
        "points": [
            "<strong>五大设计原则（CH6 P31）</strong>：① <span class=\"kw\">安全可靠</span>（冗余容错与本质安全）；② <span class=\"kw\">操作和维护方便</span>（友好人机界面与远程诊断）；③ <span class=\"kw\">实时性强</span>（满足控制周期约束）；④ <span class=\"kw\">通用性好</span>（遵循开放标准便于扩展）；⑤ <span class=\"kw\">经济效益高</span>（控制全生命周期投资与运维成本）。",
        ],
        "detail": "<p>在 10 分网络分析题或 13 分设计题最后补充 2–3 条设计原则作为总结评估，能让答案极具工程专业感。</p>",
        "mnemonic": "五原则「安-维-实-通-经」（安全可靠、维护方便、实时、通用、经济）。",
    },
]

# Top Master Dock Data
CONFUSION_TABLE = [
    ("协议效率 vs 通信效率", "协议效率 = 有效数据位 ÷ 整包总长（减分层可提高）", "通信效率 = 数据帧传输时间 ÷ 全部耗时（含竞用/等令牌排队时间）"),
    ("比特率 vs 波特率", "比特率 Sb (bps) 衡量传数能力：C = B·log₂N", "波特率 B (Baud) 衡量码元速率与信道频宽需求"),
    ("曼彻斯特 vs 差分曼彻斯特", "曼彻斯特：位中间跳变定值（1=高→低，0=低→高）", "差分曼彻斯特：中间仅同步，位始界跳=0、不跳=1（P38波形为准）"),
    ("差错内因 vs 外因", "内因：随机热噪声 → 孤立随机差错（较少）", "外因：外部冲击噪声 → 连续突发差错（工业主要原因！）"),
    ("CRC vs FCS", "CRC 是检错技术/模2除法算法", "FCS 是帧尾附加的冗余校验码字段（常用CRC生成但不限于CRC）"),
    ("中继器 / 网桥 / 路由器 / 网关", "L1中继器放大信号；L2网桥/交换机看MAC；L3路由器看IP", "网关（L3–L7协议转换器）专连异构网络（如CAN↔以太网）"),
    ("CAN 显性位 0 vs 隐性位 1", "显性位「0」：CAN_H=3.5V, CAN_L=1.5V（压差2V，仲裁胜出）", "隐性位「1」：两者均为2.5V（压差0V，被显性位覆盖）"),
    ("CAN 数据帧 vs 远程帧", "数据帧：7个域（含0~8B数据场），主动发送数据", "远程帧：6个域（无数据场），主动请求他节点发同ID数据"),
    ("互可操作性 vs 互用性", "互可操作性：不同厂家设备可连同一网协同通信", "互用性：不同厂家同类性能设备可直接互换替代"),
    ("信息层 vs 控制层 vs 现场层", "信息层：大数据高速、不苛求实时；控制层：高实时确定可重复", "现场层：不苛求高速，重智能容错、经济易增删、耐恶劣环境"),
]

MNEMONICS = [
    {"tag": "CH1 · IEC定义", "title": "双串多数字", "body": "现场总线 = 生产现场 + 双向、串行、多节点、数字通信；兼具「通信网络 + 全分布控制」双重身份。"},
    {"tag": "CH1 · 特点优势", "title": "开互智分适 · 三省一主一提高", "body": "开放性、互操作/互用、智能自治、高度分散、适应现场；省硬件/安装/维护、集成主动权、提准提可靠。"},
    {"tag": "CH2 · 硬件协议", "title": "源发道收宿 · 语语时", "body": "硬件5部分（信源/发送/信道+噪声/接收/信宿），软件2部分（报文+协议）；协议三要素：语法、语义、时序。"},
    {"tag": "CH2 · 波形防混", "title": "曼氏1降0升 · 差分跳0不跳1", "body": "曼彻斯特看中点（1高→低、0低→高）；差分曼彻斯特中点只报时，开头跳变=0、不跳=1。"},
    {"tag": "CH2 · 13分CRC", "title": "定n补零 · 异或不借 · 余补前0", "body": "生成多项式位数-1得n，M后补n个0，模2异或除法不借位，余数必须占满n位（不足高位补0）再拼M后。"},
    {"tag": "CH3 · CSMA/CD", "title": "先听再讲 · 边听边讲", "body": "冲突即停随机退避；不坚持躺平随机等，1-坚持死盯立刻发，P-坚持按概率P折中发。"},
    {"tag": "CH3 · OSI七层", "title": "物数网传会表应", "body": "L1中继(比特) → L2网桥/交换(帧) → L3路由(包) → L4端到端 → L5会话 → L6翻加压 → L7应用；异构必用网关。"},
    {"tag": "CH4/5 · CAN与三层网", "title": "显0盖隐1 · 120Ω两头挂", "body": "CAN只留L1+L2，废站址用11/29位ID，非破坏仲裁≤134μs；轿车中央网关领动力/车身/娱乐三网；三层网「大快不急/快准确定/省钱耐造」。"},
]

FORMULAS = [
    {"name": "比特率与波特率", "expr": "$S_b = (1/T)\\log_2 N$，$C = B\\log_2 N$", "note": "二进制 N=2 时，比特率(bps) = 波特率(Baud)"},
    {"name": "平均误码率", "expr": "$P_e = N_e / N \\; (N \\to \\infty)$", "note": "计算机通信要求 < 10⁻⁶；非越低越好（成本剧增）"},
    {"name": "香农信道容量", "expr": "$C = W \\log_2(1 + S/N)$", "note": "W 为信道带宽(Hz)，S/N 为信噪比功率比"},
    {"name": "奈奎斯特采样定理", "expr": "$F_s \\ge 2 F_{\\max}$", "note": "PCM 模→数转换第一步：采样 → 量化 → 编码"},
    {"name": "编码效率（奇偶）", "expr": "$R = k / (k+r)$", "note": "8位垂直 8/9；水平 q/(q+1)；纵横 pq/[(p+1)(q+1)]"},
    {"name": "关键数字速览", "expr": "43% · 134μs · 120Ω · 3.5/1.5/2.5V", "note": "总线降本43% | CAN最高优延迟≤134μs | 终端电阻120Ω | 显0/隐1电平"},
]

EXAM_STRUCTURE = [
    {"type": "概念题", "count": "5 题 × 3 分", "pts": 15, "tip": "准确表述定义与核心定语即可，不必长篇大论"},
    {"type": "简述题", "count": "5 题 × 5 分", "pts": 25, "tip": "分点清晰（①②③），理解阐述并适当延展一句"},
    {"type": "综述题", "count": "2 题 × 12 分", "pts": 24, "tip": "定义 + 特点 + 优缺点 + 应用对比，结构完整"},
    {"type": "计算题", "count": "1 题 × 13 分", "pts": 13, "tip": "必考 CRC 模2除法！必须写全竖式步骤与最终码字"},
    {"type": "设计题", "count": "1 题 × 13 分", "pts": 13, "tip": "准确绘制对应典型网络/节点结构图，切忌胡乱堆砌"},
    {"type": "网络分析题", "count": "1 题 × 10 分", "pts": 10, "tip": "综合运用三层网络、OSI设备归层、拓扑与访问控制分析"},
]
