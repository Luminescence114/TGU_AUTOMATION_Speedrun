const OSI_DATA = {
  7: { name:'第 7 层：应用层 (Application Layer)', pdu:'报文 (Message)', dev:'网关 (Gateway · 应用网关)', func:'OSI/RM 最高层，直接为网络用户或应用程序提供接口与各种网络服务（文件传输 FTP、电子邮件 SMTP、Web HTTP、远程登录 Telnet、分布式数据库与网络管理）。', ppt:'CH3_2 P39 & P58' },
  6: { name:'第 6 层：表示层 (Presentation Layer)', pdu:'报文 (带语法转换)', dev:'网关 (Gateway)', func:'处理两个通信系统交换信息的表示方式，通俗说是“翻译”：包括数据格式转换、数据加密与解密、数据压缩与恢复。', ppt:'CH3_2 P37–P38' },
  5: { name:'第 5 层：会话层 (Session Layer)', pdu:'报文 (带检查点)', dev:'网关 (Gateway)', func:'建立、维护和结束不同机器用户之间的会话关系；管理单/双向方式、令牌管理及同步检查点（崩溃后仅重传最后检查点后数据）。', ppt:'CH3_2 P35–P36' },
  4: { name:'第 4 层：传输层 (Transport Layer)', pdu:'数据段 (Segment)', dev:'网关 (Gateway)', func:'资源子网与通信子网的桥梁，真正实现源到目标“端到端”透明可靠的数据传输服务（由软件/操作系统实现，分段、差错恢复、保序）。', ppt:'CH3_2 P33–P34' },
  3: { name:'第 3 层：网络层 (Network Layer)', pdu:'数据包 / 分组 (Packet)', dev:'路由器 (Router) · 三层交换机 · 网关', func:'通信子网最高层。4大核心功能：①逻辑地址(IP)寻址；②路由选择(RIP/OSPF/BGP)；③流量控制；④拥塞控制。可连接运行不同网络协议的网段！', ppt:'CH3_2 P29–P31, P47–P53' },
  2: { name:'第 2 层：数据链路层 (Data Link Layer)', pdu:'数据帧 (Frame)', dev:'网桥 (Bridge) · 交换机 (Switch) · 网卡 NIC', func:'在相邻节点建立无差错数据链路。5大核心功能：①成帧；②差错控制；③物理地址(MAC)寻址；④流量控制；⑤接入控制(MAC介质访问控制)。网桥/交换机连接同类型网络。（注：CAN 仅含本层 LLC/MAC 与物理层！）', ppt:'CH3_2 P23–P26, P45, P64–P67' },
  1: { name:'第 1 层：物理层 (Physical Layer)', pdu:'原始比特流 (Bits)', dev:'中继器 (Repeater) · 传输介质接口', func:'最低层，利用传输介质为数据链路层提供物理连接，实现比特流透明传输。处理机械、电气、功能、过程特性（多少伏代表1/0、比特宽度、插针定义）。中继器对信号整形放大再生，延伸网段距离。', ppt:'CH3_2 P20–P21, P42–P44' }
};

const CAR_SCENARIOS = {
  door: {
    desc: '🚪 【车身车门/车窗控制 · CH4 P77 & P34】：驾驶员按下中控锁/升窗键 → 左前车窗门锁ECU采集开关量 → 经中/低速CAN总线广播带优先级的车门控制报文 → 其余三门ECU（右前/左后/右后）验收滤波收到指令 → 驱动电路+继电器/电机同步锁门升窗，并回传门锁状态！',
    steps: ['驾驶员按键(开关量)', '输入接口/隔离电路', '左前车窗门锁 ECU', 'CAN控制器/驱动器', '中、低速 CAN 总线', '其余三门 ECU & 中央网关', '驱动电路 → 门锁/车窗电机']
  },
  light: {
    desc: '💡 【前/后灯光节点控制 · CH4 P79–80】：拨动灯光拨杆 → 输入接口传给前灯光ECU（或经中/低速CAN总线由中央ECU转发） → 单片机输出控制信号 → 驱动电路 → 继电器吸合 → 点亮远光/近光/转向/雾灯，同时灯状态信号经隔离电路反馈回单片机自检！',
    steps: ['灯光拨杆(开关量)', '中、低速 CAN 总线', '前/后灯光 ECU(单片机)', '驱动电路', '继电器', '远/近/转向/雾灯', '状态反馈 → 隔离电路 → 单片机']
  },
  abs: {
    desc: '🛑 【高速动力安全控制 · CH4 P78】：轮速传感器检测到抱死趋势 → ABS ECU 经高速 CAN 总线发出最高优先级报文（非破坏性仲裁保证 ≤134μs 优先通过！）→ 联动发动机 ECU、整车控制 ECU 与中央网关同步降扭并点亮仪表盘告警！',
    steps: ['轮速/制动传感器', '输入接口', 'ABS ECU (高优先级ID)', '高速 CAN 总线(非破坏仲裁)', '发动机/整车 ECU + 中央网关', '制动液压执行器 & 组合仪表告警']
  },
  radio: {
    desc: '🎵 【娱乐系统控制 · CH4 P76】：操作中控收音机/导航面板 → 娱乐节点经低速 CAN 总线与中央控制器 ECU（带网关功能）交互，实时性要求低，避免占用高速动力总线带宽！',
    steps: ['面板按键(开关量)', '输入/输出接口', '收音机 / 导航 ECU', 'CAN控制器', '低速 CAN 总线', '中央控制器 ECU (网关)']
  }
};

const FLASHCARDS = [
  { id:'f1', cat:'CH1 概念', q:'现场总线的 IEC 准确定义是什么？（4个黄金定语）', a:'一种应用在<strong>生产现场</strong>，在现场设备之间、现场设备与控制装置之间进行<strong>双向、串行、多节点、数字通信</strong>的技术。（CH1 P6）' },
  { id:'f2', cat:'CH1 概念', q:'控制网络的定义是什么？', a:'将多个分散在生产现场、具有数字通信功能的测控仪表作为<strong>网络节点</strong>，采用公开、规范的通信协议，以现场总线为通信连接纽带，连接成相互沟通信息、共同完成自控任务的<strong>网络系统与控制系统</strong>。（CH1 P9）' },
  { id:'f3', cat:'CH1 综述', q:'现场总线系统的 5 大技术特点是什么？（口诀：开互智散适）', a:'①<strong>系统的开放性</strong>；②<strong>互可操作性与互用性</strong>；③<strong>现场设备的智能化与功能自治性</strong>；④<strong>系统结构的高度分散性</strong>；⑤<strong>对现场环境的适应性</strong>（多介质、强抗干扰、两线制供电+本质安全防爆）。' },
  { id:'f4', cat:'CH1 综述', q:'现场总线系统的 5 大优势与 1 核心劣势是什么？', a:'<strong>5优势</strong>：省硬件投资、省安装费、省维护开销、用户具系统集成主动权、提高准确性与可靠性。<br><strong>劣势</strong>：网络通信的<strong>传输延迟、瞬时错误、丢包、收发次序不一致</strong>破坏传统控制系统原有<strong>确定性</strong>，使分析综合更复杂。' },
  { id:'f5', cat:'CH2 简述', q:'数据通信系统的硬件 5 部分与软件 2 部分分别是什么？', a:'<strong>硬件（5）</strong>：信源、发送设备、信道（传输介质）、接收设备、信宿。<br><strong>软件（2）</strong>：传输报文、通信协议。（可配 CH2 P11 单向模型图作答）' },
  { id:'f6', cat:'CH2 简述', q:'网络传输介质的五大特性是什么？（口诀：物传连地抗）', a:'①<strong>物理特性</strong>；②<strong>传输特性</strong>（数字/模拟、调制、容量、频段）；③<strong>连通特性</strong>（点-点/多点）；④<strong>地理范围</strong>（最大距离）；⑤<strong>抗干扰性</strong>。（CH2 P14）' },
  { id:'f7', cat:'CH2 概念', q:'通信协议的定义及三要素是什么？', a:'控制数据通信与理解通信数据意义的一组规则。<br><strong>三要素</strong>：①<strong>语法</strong>（数据结构、格式、顺序）；②<strong>语义</strong>（帧位流每部分含义）；③<strong>时序</strong>（发送时间与发送速率）。（CH2 P15）' },
  { id:'f8', cat:'CH2 概念', q:'比特率与波特率的区别及换算公式？', a:'<strong>比特率 C</strong>：每秒传输二进制位数（bps），衡量数据传送能力。<br><strong>波特率 B</strong>：每秒传输信号/波形个数（Baud），衡量传输频带宽度。<br>关系：<strong>C = B · log₂N</strong>（N 为离散状态数）。' },
  { id:'f9', cat:'CH2 概念', q:'误码率公式及含义？协议效率与通信效率是什么？', a:'<strong>误码率</strong>：P_e = N_e / N（出错位数/总位数，N→∞，计算机通信要求 &lt; 10⁻⁶，并非越低越好）。<br><strong>协议效率</strong>：有效数据位 / 整个数据包长度。<br><strong>通信效率</strong>：数据帧传输时间 / 发送报文所有时间（含竞用或等令牌排队时间）。' },
  { id:'f10', cat:'CH2 简述', q:'什么是编码？为什么要编码？有哪四种编码方式？', a:'<strong>定义</strong>：将数据信息转化为电磁/电信号的过程。<br><strong>目的</strong>：信息经通信网络传输前必须转为适配硬件和信道的电磁信号。<br><strong>四种方式</strong>：数字-数字、模拟-数字(CODEC/PCM)、数字-模拟(Modem/ASK·FSK·PSK)、模拟-模拟。' },
  { id:'f11', cat:'CH2 简述', q:'串行传输与并行传输的定义及 3 点核心对比？', a:'<strong>串行</strong>：逐位在一条线上传 → 速度低、成本低、<strong>支持长距离</strong>（网络均用串行）。<br><strong>并行</strong>：成组在多条通道同时传 → 速度快、成本高、因电容感应<strong>不支持长距离</strong>（用于机内总线）。' },
  { id:'f12', cat:'CH2 概念', q:'单工、半双工、全双工通信的区别？', a:'<strong>单工</strong>：单向通信，无反向交互；<br><strong>半双工</strong>：双向交替通信，双方可发但不能同时发收；<br><strong>全双工</strong>：双向同时发送和接收。' },
  { id:'f13', cat:'CH2 简述', q:'传输差错产生的内因和外因是什么？哪个是主要原因？', a:'<strong>内因</strong>：信道固有持续的<strong>随机热噪声</strong>（产生孤立随机差错，较少）及线路衰减/畸变/回音/串扰。<br><strong>外因</strong>：外界短暂<strong>冲击噪声</strong>（闪电、开关跳火、强电磁场、电源波动），产生<strong>突发差错</strong>，是<strong>主要原因</strong>！' },
  { id:'f14', cat:'CH2 简述', q:'差错控制有哪两大类方法？编码效率公式及举例？', a:'①<strong>传输信息中附加冗余度</strong>（检错码[奇偶/CRC]+ARQ重发；纠错码[海明]+FEC纠错）；②<strong>传输方法中附加冗余度</strong>（回送[比较/校验字符]、连发[并列/重复]）。<br><strong>编码效率</strong>：R = k/n = k/(k+r)（如 8 位字符垂直奇偶校验 R = 8/9）。' },
  { id:'f15', cat:'CH2 计算', q:'CRC 计算拿满 13 分必须警惕哪两大陷阱？', a:'① 必须写出<strong>完整的模2除法竖式过程 + 最终发送码字 T(X)</strong>，只写公式不得满分；<br>② 除数 P(X) 最高次为 n 时，余数必须严格占 <strong>n 位</strong>，若不足 n 位须<strong>高位补 0</strong>（如 CH2 P111：n=5，余数 1110 实际为 01110）！' },
  { id:'f16', cat:'CH3 综述', q:'星型、环型、总线型拓扑的核心优缺点速答？', a:'<strong>星型</strong>：优=管理/隔离易、延迟短；缺=电缆贵、中央节点瓶颈/单点瘫痪。<br><strong>环型</strong>：优=电缆短、可用光纤、<strong>实时性好</strong>；缺=单点故障全网瘫、查错难、轻载利用率低。<br><strong>总线型</strong>：优=省电缆费用低、无源可靠易扩充；缺=距离有限、查错难、CSMA/CD无严格实时性。' },
  { id:'f17', cat:'CH3 简述', q:'什么是总线“冲突”？CSMA/CD 三种坚持退避算法是什么？', a:'<strong>冲突</strong>：同一时刻多个节点同时向共享线路发信号，信号相互混淆破坏。<br><strong>三种算法</strong>：①<strong>不坚持</strong>（忙直接等随机时间）；②<strong>1-坚持</strong>（忙持续听，空立刻发，冲突等随机时间）；③<strong>P-坚持</strong>（空以概率P发，忙持续听至空重复）。' },
  { id:'f18', cat:'CH3 笔记新增', q:'默写 OSI 7 层体系结构，并指出中继器、网桥、交换机、路由器、网关分别在哪一层？', a:'自底向上：<strong>1物理层→2数据链路层→3网络层→4传输层→5会话层→6表示层→7应用层</strong>。<br>设备：L1=<strong>中继器</strong>；L2=<strong>网桥、二层交换机</strong>(MAC)；L3=<strong>路由器</strong>(IP)；L3~7=<strong>网关</strong>(异构协议转换)。' },
  { id:'f19', cat:'CH3 分析', q:'同类型控制网段互联 vs 不同类型网段互联分别用什么设备？', a:'<strong>同类型总线网段</strong>之间采用<strong>中继器</strong>（延伸距离）或<strong>网桥</strong>（过滤隔离）；<br><strong>不同类型（异构）总线网段</strong>之间必须采用<strong>网关</strong>进行协议转换！（CH3_2 P8）' },
  { id:'f20', cat:'CH4 设计', q:'典型轿车 CAN 控制系统三大子网分别用什么速率的 CAN 总线，由谁互联？', a:'由<strong>中央控制器 ECU（带网关功能）</strong>统一互联：<br>①<strong>低速 CAN</strong> → 娱乐系统（收音机、导航、车载电话、电视）；<br>②<strong>中、低速 CAN</strong> → 车身系统（四门车窗门锁、前/后灯光、座椅、车顶、空调、仪表）；<br>③<strong>高速 CAN</strong> → 动力系统（整车、发动机、ABS、ASR、变速箱、撞车监测、悬挂、牵引力、安全气囊）。' },
  { id:'f21', cat:'CH4 笔记重点', q:'CAN 总线节点如何实现对车身/车门/灯光的控制？', a:'① 按键/传感器开关量经<strong>输入接口/隔离电路</strong>送本地单片机(ECU)；② 经 <strong>CAN控制器 &amp; CAN驱动器</strong>通过中/低速 CAN 总线发出带优先级标识符报文；③ 目标节点验收滤波后经<strong>单片机 → 驱动电路 → 继电器/电机</strong>执行动作，状态信号经隔离电路回传形成闭环！' },
  { id:'f22', cat:'CH5 笔记红字', q:'分布式控制系统(DCS)的核心特点 & 三层分布式工业控制网络是哪三层？', a:'DCS核心特点：<strong>集中管理、分散控制</strong>（4C技术）。<br><strong>三层网络</strong>：①<strong>信息层</strong>（大数据量、高速、实时性要求不高，以太网）；②<strong>控制层</strong>（高实时、确定可重复，PLC/控制器）；③<strong>现场设备层</strong>（速度不苛求、经济智能抗恶劣环境，传感器/变送器）。' }
];

const QUIZ_BANK = [
  { ch:'ch1', q:'1. 根据 IEC 定义，现场总线在现场设备间实现的是哪种通信技术？', opts:['单向、并行、点对点、模拟通信','双向、串行、多节点、数字通信','双向、并行、多节点、模拟通信','单向、串行、多节点、数字通信'], ans:1, exp:'CH1 P6 原文：双向、串行、多节点、数字通信技术。' },
  { ch:'ch1', q:'2. 现场总线系统相对传统模拟控制系统的主要劣势是什么？', opts:['不能节省安装电缆和硬件费用','网络延迟、丢包、错序破坏了传统控制系统的确定性','无法连接不同厂商的设备','必须大量使用 A/D、D/A 转换器'], ans:1, exp:'CH1 P22：网络延迟、瞬时错误、丢包与收发次序不一致破坏确定性，使分析综合更复杂。' },
  { ch:'ch2', q:'3. 数据通信系统的“软件”由哪两部分组成？', opts:['信源和信宿','发送设备和接收设备','传输报文和通信协议','操作系统和数据库'], ans:2, exp:'CH2 P10：硬件5部分（信源/发送设备/信道/接收设备/信宿），软件2部分（传输报文、通信协议）。' },
  { ch:'ch2', q:'4. 通信协议的三要素是？', opts:['物理特性、传输特性、抗干扰性','语法、语义、时序','比特率、波特率、误码率','发送、传播、排队'], ans:1, exp:'CH2 P15 & 手写笔记红字：语法、语义、时序。' },
  { ch:'ch2', q:'5. 某通信系统波特率为 1600 Baud，每个信号状态可表示 3 位二进制数据（N=8），其比特率是？', opts:['1600 bps','3200 bps','4800 bps','12800 bps'], ans:2, exp:'CH2 P18 & P43：C = B · log₂N = 1600 × 3 = 4800 bps。' },
  { ch:'ch2', q:'6. 计算机通信中，引起传输差错的“主要原因”是？', opts:['信道固有热噪声引起的随机差错','外界冲击噪声引起的突发差错','线路直流分量过大','协议分层过少'], ans:1, exp:'CH2 P89：冲击噪声呈突发状，幅度大且无法仅靠提高信号幅度避免，是主要原因。' },
  { ch:'ch2', q:'7. 8位二进制字符采用垂直奇偶校验（附加1位校验位），其编码效率 R 为？', opts:['7/8','8/9','1/9','9/8'], ans:1, exp:'CH2 P101：R = k/(k+r) = 8/(8+1) = 8/9。' },
  { ch:'ch2', q:'8. 计算 CRC 时，若生成多项式 P(X)=X⁵+X⁴+X²+1，模2除法算出余式 R(X)=X³+X²+X（即1110），则应拼在 M 后的 5 位冗余码是？', opts:['1110','11100','01110','00111'], ans:2, exp:'CH2 P111 易错点：n=5 时余数必须严格 5 位，不足须高位补 0 → 01110！' },
  { ch:'ch3', q:'9. 下列拓扑结构中，采用令牌控制、可使用光纤且网络实时性好，但单节点故障易引起全网故障的是？', opts:['星型拓扑','环型拓扑','总线型拓扑','树型拓扑'], ans:1, exp:'CH3_1 P50–P52：环型拓扑单向令牌传输，实时性好可用光纤，但单点故障引起全网故障。' },
  { ch:'ch3', q:'10. CSMA/CD 三种退避算法中，“介质忙时不再继续监听，直接等待一段随机时间后再听”的是？', opts:['不坚持 CSMA','1-坚持 CSMA','P-坚持 CSMA','令牌传递算法'], ans:0, exp:'CH3_1 P115：不坚持=忙就撤，等随机时间再听；1-坚持和 P-坚持在忙时都持续监听。' },
  { ch:'ch3', q:'11. 【手写笔记重点】在 OSI 7层参考模型中，中继器、网桥、路由器、网关分别主要工作在？', opts:['L1、L2、L3、L3~7','L2、L3、L4、L7','L1、L1、L2、L3','L1、L3、L2、L7'], ans:0, exp:'CH3_2 P41：物理层=中继器，数据链路层=网桥/交换机，网络层=路由器，网络/传输/应用层=网关。' },
  { ch:'ch3', q:'12. 【手写笔记重点】将两个运行不同通信协议的异构控制网段（如现场总线网段与上层以太网）互联，应选用？', opts:['中继器','网桥','集线器','网关'], ans:3, exp:'CH3_2 P8 & P57：同类型总线网段用中继器或网桥；不同类型异构网段必须用网关做协议转换！' },
  { ch:'ch4', q:'13. CAN 总线遵循 OSI 参考模型，其协议标准本身仅定义了哪两层？', opts:['应用层和传输层','物理层和数据链路层（LLC+MAC）','网络层和物理层','数据链路层和网络层'], ans:1, exp:'CH4 P10–P11：CAN 仅定义物理层和数据链路层（含 LLC 与 MAC 子层），应用层由微控制器完成。' },
  { ch:'ch4', q:'14. 【手写笔记重点】在典型轿车 CAN 控制系统中，四门车窗/门锁、前/后灯光 ECU 挂接在哪条总线上？', opts:['高速 CAN 总线（动力系统）','中、低速 CAN 总线（车身系统）','低速 CAN 总线（娱乐系统）','工业以太网'], ans:1, exp:'CH4 P75 & P77：娱乐=低速CAN，车身(四门车窗门锁/灯光/座椅/空调/仪表)=中、低速CAN，动力=高速CAN。' },
  { ch:'ch5', q:'15. 【手写笔记重点】在三层结构的分布式工业控制网络中，要求“通信数据量大、高速链路、对实时性要求不高”的是？', opts:['信息层','控制层','现场设备层','物理层'], ans:0, exp:'CH5 P21：信息层（最上层）大数据量、对实时性要求不高；控制层高实时确定可重复；设备层面向现场传感器。' },
  { ch:'ch1', q:'16. 在企业网络三层次（ERP / MES / FCS）结构中，处于中间层、负责制造执行与车间生产调度的是？', opts:['ERP（企业资源计划层）','MES（制造执行系统层）','FCS（现场总线控制层）','PLC（可编程逻辑层）'], ans:1, exp:'CH1：企业网络三层次由上而下为 ERP（企业管理决策）→ MES（制造执行与调度）→ FCS（现场控制层）。' },
  { ch:'ch1', q:'17. 与传统 4~20mA 模拟控制系统相比，现场总线控制系统在现场信号与供电结构上的显著特点是？', opts:['每台变送器必须单独拉一对电缆回控制室','一对电线上可传输多个数字信号并同时为现场设备供电','现场设备外仍需大量集中式 A/D、D/A 转换模块','只能传输单向测量值，不能下发控制指令'], ans:1, exp:'CH1 P13–P16：现场总线一对电线可传多路数字信号并两线制供电，控制功能下放现场，省去大量 A/D、D/A 部件。' },
  { ch:'ch2', q:'18. 下列关于曼彻斯特编码（Manchester）的说法，正确的是？', opts:['仅在数据为“1”时电平跳变，连“0”容易丢失同步','每个比特位中间必有一次跳变，自带时钟同步且无直流分量','属于模拟-数字编码方式，必须使用调制解调器','编码效率比不归零码（NRZ）高一倍'], ans:1, exp:'CH2 P35–P36：曼彻斯特编码每位中央均有跳变，既表征数据又携带同步时钟信号，且消除直流分量。' },
  { ch:'ch2', q:'19. 模拟信号转换为数字信号的 PCM（脉冲编码调制）过程，依次包含哪三个步骤？', opts:['调制 → 解调 → 滤波','采样 → 量化 → 编码','编码 → 调制 → 放大','采样 → 编码 → 调制'], ans:1, exp:'CH2 P30：PCM 模拟-数字编码三步骤依次为：采样（时间离散化）→ 量化（幅值离散化）→ 编码（转为二进制码流）。' },
  { ch:'ch2', q:'20. 关于串行传输与并行传输的对比，下列说法正确的是？', opts:['并行传输只需一条信道，最适合远距离工业通信','串行传输因信道间电容感应严重，仅用于计算机内部总线','并行传输速度快但成本高且受线间干扰限制，网络普遍采用串行传输','串行传输一次同时发送 8 个比特，速度远高于并行传输'], ans:2, exp:'CH2 P62–P66：串行一位一位传、成本低支持远距离（网络普遍采用）；并行多位同传、速度快但线间电容感应不适合远距离。' },
  { ch:'ch2', q:'21. 不经载波调制、直接在线路上传送原始矩形脉冲数字信号的传输方式称为？', opts:['基带传输','频带（载波）传输','宽带传输','异步转移模式（ATM）'], ans:0, exp:'CH2 P76–P78：基带传输直接在信道上传送未经调制的原始数字基带信号；载波/宽带传输需经调制搬移到高频段。' },
  { ch:'ch3', q:'22. 在总线型拓扑结构中，为了消除信号到达传输线末端时产生的反射干扰，必须在总线两端安装？', opts:['中继器','集线器','终端匹配电阻','协议网关'], ans:2, exp:'CH3_1：总线型拓扑采用无源共享总线，两端加装终端匹配电阻可吸收信号能量、防止末端反射。' },
  { ch:'ch3', q:'23. 下列介质访问控制（MAC）方式中，属于受控（确定性）访问、不会在重负载下发生信道碰撞的是？', opts:['不坚持 CSMA','1-坚持 CSMA/CD','令牌传递（Token Passing）','P-坚持 CSMA'], ans:2, exp:'CH3_1：CSMA/CD 属于随机竞争型访问；令牌环、令牌总线和 TDM 属于受控确定性访问，无碰撞、实时性可预测。' },
  { ch:'ch3', q:'24. 【手写笔记重点】在 OSI 七层参考模型中，物理层、数据链路层、网络层对应的协议数据单元（PDU）分别是？', opts:['帧、比特、分组','比特、帧、分组（数据包）','分组、帧、报文','比特、报文、帧'], ans:1, exp:'CH3_2：L1 物理层=比特（Bit），L2 数据链路层=帧（Frame），L3 网络层=分组/数据包（Packet），L4 传输层=报文段。' },
  { ch:'ch4', q:'25. CAN 总线多节点同时发送时采用非破坏性逐位仲裁机制，以下规则正确的是？', opts:['隐性位“1”覆盖显性位“0”，ID 数值越大优先级越高','显性位“0”覆盖隐性位“1”，ID 数值越小优先级越高','发生冲突时所有节点立即停止并随机退避重发','必须由中央主站轮询分配发送权'], ans:1, exp:'CH4 P13–P16：CAN 总线“线与”特性使显性位 0 覆盖隐性位 1，标识符 ID 值越小越先保持显性、优先级越高，高优节点无损继续发送。' },
  { ch:'ch4', q:'26. 高速 CAN 总线采用差分双绞线（CAN_H / CAN_L），为防止高速信号反射，总线两端各并联的终端匹配电阻标准值为？', opts:['50 Ω','75 Ω','120 Ω','300 Ω'], ans:2, exp:'CH4：高速 CAN（ISO 11898）两端各并联 1 个 120Ω 终端电阻（总线等效阻抗约 60Ω）。' },
  { ch:'ch4', q:'27. 在典型轿车 CAN 控制系统中，发动机、ABS/ASR、变速箱、安全气囊等高实时动力节点挂接在哪条总线上？', opts:['低速 CAN 总线（娱乐系统）','中、低速 CAN 总线（车身系统）','高速 CAN 总线（动力系统）','LIN 局部互联子网'], ans:2, exp:'CH4 P75 & P78：动力系统（发动机、ABS、ASR、变速箱、撞车监测、悬挂、牵引力、安全气囊）对实时性要求最高，接高速 CAN。' },
  { ch:'ch4', q:'28. CAN 总线标准定义了四种报文帧类型，其中用于节点向总线主动请求其他节点回传指定数据的帧是？', opts:['数据帧（Data Frame）','远程帧（Remote Frame）','错误帧（Error Frame）','过载帧（Overload Frame）'], ans:1, exp:'CH4：CAN 四种帧：数据帧（发数据）、远程帧（请求指定 ID 数据，不含数据场）、错误帧（报错）、过载帧（请求延时）。' },
  { ch:'ch5', q:'29. 【手写笔记红字】集散控制系统（DCS）最核心的体系结构特征可概括为八个字，即？', opts:['集中控制、分散管理','集中管理、分散控制','完全集中、统一采集','点对点连、模拟传输'], ans:1, exp:'CH5：DCS（Distributed Control System）融合 4C 技术，核心特点是“集中管理、分散控制”，兼顾全局优化与危险分散。' },
  { ch:'ch5', q:'30. 在 DCS 典型四级网络结构（Mnet / Snet / Cnet / Fnet）中，位于最底层、直接连接现场传感器与执行器的是？', opts:['Mnet（工厂管理网）','Snet（车间监控网）','Cnet（控制网）','Fnet（现场总线网）'], ans:3, exp:'CH5：DCS 四级结构自顶向下为 Mnet（管理）→ Snet（监控）→ Cnet（控制）→ Fnet（现场设备总线网）。' }
];

const MOCK_PAPERS = [
  {
    id: 'A',
    title: '模拟卷 A · 核心高频押题卷',
    subtitle: '命中率最高 · 聚焦考纲核心 + 轿车车身车门控制 + 补0陷阱CRC',
    focus: '适合第一轮模拟：覆盖 CH1现场总线综述、CH2系统构成/协议/介质/串并/CRC补0陷阱、CH3星环拓扑与OSI归层、CH4轿车车身车门设计、CH5车间多网段互联。',
    groups: [
      {
        key: 'concept', title: '一、概念题（共 5 题，每题 3 分，共 15 分）', hint: '答出准确定义与核心要素即可得分',
        items: [
          { q: '1. 现场总线（IEC 定义）', pts: 3, ans: '一种应用在<strong>生产现场</strong>，在现场设备之间、现场设备与控制装置之间进行<strong>双向、串行、多节点、数字通信</strong>的技术。<span class="pt-mark">四定语缺一扣0.5分</span>（CH1 P6）' },
          { q: '2. 通信协议及其三要素', pts: 3, ans: '通信设备之间控制数据通信与理解通信数据意义的一组规则<span class="pt-mark">1.5分</span>。三要素：<strong>语法</strong>（数据结构、格式与顺序）、<strong>语义</strong>（帧位流各部分含义）、<strong>时序</strong>（数据发送的时间与速率）<span class="pt-mark">1.5分</span>。（CH2 P15）' },
          { q: '3. 比特率与波特率', pts: 3, ans: '<strong>比特率</strong>：单位时间内传输的二进制数据位数（单位 bps/b·s⁻¹），衡量数据传送能力<span class="pt-mark">1分</span>；<strong>波特率</strong>：每秒钟传输信号（波形变化）的个数（单位 Baud），衡量传输频带宽度<span class="pt-mark">1分</span>；换算关系：<i>C</i> = <i>B</i> · log<sub>2</sub><i>N</i><span class="pt-mark">1分</span>。（CH2 P17–18）' },
          { q: '4. 误码率（含公式及参数含义）', pts: 3, ans: '二进制数据位（码元）在数据传输系统中被传错的概率，是衡量传输可靠性的核心指标<span class="pt-mark">1分</span>。公式：<strong><i>P</i><sub>e</sub> = <i>N</i><sub>e</sub> / <i>N</i></strong>（理论 <i>N</i>→∞），其中 <i>N</i> 为传输二进制数据总位数，<i>N</i><sub>e</sub> 为出错的位数<span class="pt-mark">2分</span>。（CH2 P22）' },
          { q: '5. 网关（Gateway）', pts: 3, ans: '又称<strong>网间协议转换器</strong>，是一种用于<strong>异构型网络互联</strong>的设备，主要功能是在不同通信协议/操作系统的网络间完成<strong>协议转换</strong>和<strong>数据重新分组</strong>（通常工作在网络层、传输层和应用层）<span class="pt-mark">3分</span>。（CH3_2 P57–58）' }
        ]
      },
      {
        key: 'short', title: '二、简述题（共 5 题，每题 5 分，共 25 分）', hint: '需在定义基础上适当延展组成、特点或对比',
        items: [
          { q: '1. 简述数据通信系统的软硬件组成部分，并画出单向数据传输模型简图。', pts: 5, ans: '数据通信系统是软硬件结合体：①<strong>硬件 5 部分</strong>：信源、发送设备、信道（传输介质）、接收设备、信宿<span class="pt-mark">2分</span>；②<strong>软件 2 部分</strong>：传输报文、通信协议<span class="pt-mark">1分</span>；③<strong>单向模型图</strong>：标注源系统（信源→发送设备）→传输系统（传输介质）→目的系统（接收设备→信宿），下方用箭头标出通信报文与通信协议作用于收发设备<span class="pt-mark">2分</span>。（参考图 2-1）' },
          { q: '2. 简述网络传输介质的定义及其五大特性。', pts: 5, ans: '<strong>定义</strong>：发送设备到接收设备之间信号传递所经过的媒介（分有线和无线）<span class="pt-mark">1分</span>。<br><strong>五大特性</strong>（每条0.8分共4分）：①<strong>物理特性</strong>（物理结构描述）；②<strong>传输特性</strong>（数字/模拟信号、调制、容量、频率范围）；③<strong>连通特性</strong>（点-点或多点连接）；④<strong>地理范围</strong>（最大传输距离）；⑤<strong>抗干扰性</strong>（防噪声与电磁干扰能力）。（CH2 P13–14）' },
          { q: '3. 什么是数据编码？为什么要进行编码？列举四种基本编码形式。', pts: 5, ans: '<strong>定义</strong>：将数据信息转化为电磁/电信号的过程<span class="pt-mark">1.5分</span>。<br><strong>目的（为什么编码）</strong>：信息在通过通信网络传输前，不能直接发送原始数据，必须转化为适配通信硬件和传输介质特性的电磁信号才能可靠传输<span class="pt-mark">1.5分</span>。<br><strong>四种编码形式</strong>：①数字-数字；②模拟-数字（CODEC/PCM）；③数字-模拟（Modem/ASK·FSK·PSK）；④模拟-模拟<span class="pt-mark">2分</span>。（CH2 P29–30）' },
          { q: '4. 简述串行传输与并行传输的定义，并从速度、成本、距离三方面对比其特点。', pts: 5, ans: '<strong>定义</strong>：串行传输是数据一位一位在一条通信线上传输；并行传输是数据成组在两条以上并行通道上同时传输<span class="pt-mark">2分</span>。<br><strong>三方面对比</strong>：①<strong>速度</strong>：串行较低（一次一位），并行快（1比特时间传1字符）<span class="pt-mark">1分</span>；②<strong>成本</strong>：串行低（仅1信道），并行高（8位需8条独立信道）<span class="pt-mark">1分</span>；③<strong>距离</strong>：串行支持长距离（网络普遍采用），并行因信道间电容感应不支持长距离（多用于机内总线）<span class="pt-mark">1分</span>。（CH2 P62–66）' },
          { q: '5. 【手写笔记重点】简述 OSI 7层参考模型的层次划分（自底向上），并指出中继器、网桥、交换机、路由器、网关分别工作在哪一层？', pts: 5, ans: '<strong>自底向上 7 层</strong>：1.物理层 → 2.数据链路层 → 3.网络层 → 4.传输层 → 5.会话层 → 6.表示层 → 7.应用层<span class="pt-mark">2分</span>。<br><strong>设备归层</strong>：①<strong>中继器</strong>：第1层（物理层）<span class="pt-mark">0.5分</span>；②<strong>网桥、二层交换机</strong>：第2层（数据链路层，按MAC寻址）<span class="pt-mark">1分</span>；③<strong>路由器</strong>（及三层交换机）：第3层（网络层，按IP寻址）<span class="pt-mark">0.75分</span>；④<strong>网关</strong>：网络层、传输层及应用层（L3–L7，异构协议转换）<span class="pt-mark">0.75分</span>。（CH3_2 P17, P41）' }
        ]
      },
      {
        key: 'essay', title: '三、综述题（共 2 题，每题 12 分，共 24 分）', hint: '结合定义、特点、优缺点及应用全面分点阐述',
        items: [
          { q: '1. 试全面综述现场总线控制系统的结构特点、技术特点及其优势与劣势。', pts: 12, ans: '<strong>（1）核心概念</strong>：以测控设备为节点、公开协议互联的开放全分布控制系统<span class="pt-mark">1分</span>。<br><strong>（2）结构特点</strong>：①控制与I/O模块下放至现场设备，不依赖控制室，实现<strong>彻底分散控制</strong>；②<strong>一对电线上传输多个信号</strong>（参数、状态、故障）并同时供电；③现场设备以外<strong>不再需要 A/D、D/A 转换部件</strong>，极大简化布线<span class="pt-mark">2.5分</span>。<br><strong>（3）五大技术特点</strong>：①系统的开放性；②互可操作性与互用性（不同厂商同类设备可互换）；③现场设备的智能化与功能自治性；④系统结构的高度分散性；⑤对现场环境的适应性（多介质、强抗干扰、两线制供电与本质安全防爆）<span class="pt-mark">4分</span>。<br><strong>（4）五大优势</strong>：①节省硬件数量与投资；②节省安装费用；③节省维护开销；④用户具有系统集成主动权；⑤提高系统准确性与可靠性<span class="pt-mark">2.5分</span>。<br><strong>（5）核心劣势</strong>：网络通信存在<strong>传输延迟、瞬时错误、数据包丢失、收发次序不一致</strong>，破坏了传统控制系统原本具有的<strong>确定性</strong>，使分析综合变复杂，如何满足实时性与确定性是设计关键<span class="pt-mark">2分</span>。（CH1 P13–22）' },
          { q: '2. 试比较分析星型拓扑结构与环型拓扑结构的工作特点、优点、缺点及适用场景。', pts: 12, ans: '<strong>（1）星型拓扑（6分）</strong>：<br>• <strong>特点</strong>：各节点经独立链路直连中央节点，任何通信必经中央节点，集中式控制（如 PBX）<span class="pt-mark">1.5分</span>；<br>• <strong>优点</strong>：①结构简单便管理；②控制组网容易、访问协议简单；③集中控制，故障检测与隔离方便，单点故障不影响全网；④延迟时间短、误码率低<span class="pt-mark">2.5分</span>；<br>• <strong>缺点</strong>：①需大量电缆费用高、安装维护难；②中央节点负担重成瓶颈，一旦故障致全网瘫痪，对可靠性冗余要求极高；③各站分布处理能力低；④点对点连接共享数据能力差<span class="pt-mark">2分</span>。<br><strong>（2）环型拓扑（6分）</strong>：<br>• <strong>特点</strong>：所有节点连成封闭物理环，信号单向传输，目的节点识别地址提取信息加确认标记、发送节点清除，采用<strong>令牌控制机制</strong><span class="pt-mark">1.5分</span>；<br>• <strong>优点</strong>：①电缆长度短；②增删工作站简单；③简化路径选择；④极适合用光纤（高速抗干扰）；⑤<strong>网络实时性好</strong><span class="pt-mark">2.5分</span>；<br>• <strong>缺点</strong>：①对环接口要求高；②<strong>单节点故障引起全网故障</strong>；③非集中控制、故障检测困难；④令牌方式在轻载时信道利用率低；⑤节点过多时速度慢<span class="pt-mark">2分</span>。（CH3_1 P43–52）' }
        ]
      },
      {
        key: 'calc', title: '四、计算题（共 1 题，13 分）', hint: '必须写出完整模2除法竖式过程与最终完整发送码字',
        items: [
          {
            q: '已知待发送的二进制信息位 M = 1010001101（对应 M(X) = X⁹+X⁷+X³+X²+1），采用循环冗余码（CRC）进行差错检测，生成多项式 P(X) = X⁵+X⁴+X²+1。请写出完整的模 2 除法计算过程，求出 5 位冗余码 R，并写出最终在信道上发送的完整 CRC 码字 T。',
            pts: 13,
            crcPreset: ['1010001101', '110101'],
            ans: '<strong>步骤 1（定除数与补零）</strong><span class="pt-mark">2分</span>：P(X) = X⁵+X⁴+X²+1 → 除数 P = <code>110101</code>（最高次幂 n = 5）；在 M 后补 5 个 0 得被除数 X⁵·M(X) = <code>101000110100000</code>。<br><strong>步骤 2（模2除法竖式，异或运算无进借位）</strong><span class="pt-mark">7分</span>：<pre class="crc-pre" style="margin:6px 0;">         1101010110   ← 商 Q(X)\n        ┌────────────────\n110101  │ 101000110100000   ← X^5·M(X)\n         110101\n         ──────\n          111011\n          110101\n          ──────\n            111010\n            110101\n            ──────\n              111110\n              110101\n              ──────\n                101100\n                110101\n                ──────\n                 110010\n                 110101\n                 ──────\n                   01110   ← 余数 R（严格5位，高位补0！）</pre><strong>步骤 3（写出冗余码与完整发送码字）</strong><span class="pt-mark">4分</span>：<br>• 商 Q = <code>1101010110</code>；余式 R(X) = X³+X²+X，补足 5 位冗余码 <strong>R = <code>01110</code></strong>（⚠️ 易错陷阱：不能漏写前导 0！）；<br>• 最终发送的完整 CRC 码字 <strong>T = <code>101000110101110</code></strong>（接收端除以 110101 余 00000，验算无误）。'
          }
        ]
      },
      {
        key: 'design', title: '五、设计题（共 1 题，13 分）', hint: '精准绘制对应逻辑结构图，严禁堆砌多个无关图纸',
        items: [
          {
            q: '【手写笔记红字靶点】请绘制典型轿车 CAN 控制系统的网络总拓扑图及车身系统（含四门车窗/门锁、前/后灯光等）网络节点逻辑结构图，并简要说明轿车车身与车门节点是如何通过 CAN 总线实现控制的。',
            pts: 13,
            jumpId: 'ch4-car',
            ans: '<strong>一、总拓扑图绘图要点（CH4 P75）</strong><span class="pt-mark">3分</span>：<br>• 顶部画<strong>中央控制器 ECU（带网关功能）</strong>；向下分三条双向箭头分别标明：左<strong>低速 CAN 总线 → 娱乐系统</strong>、中<strong>中、低速 CAN 总线 → 车身系统</strong>、右<strong>高速 CAN 总线 → 动力系统</strong>。<br><strong>二、车身系统网络节点逻辑结构图要点（CH4 P77）</strong><span class="pt-mark">7分</span>：<br>• 中间画<strong>双线中、低速 CAN 总线</strong>，<strong>两端必须画出终端电阻</strong><span class="pt-mark">1.5分</span>；<br>• 上下挂接<strong>中央控制器 ECU</strong>（仅含 ECU + CAN控制器，无外部I/O）及车身节点：<strong>左前/左后/右前/右后车窗门锁 ECU、前灯光 ECU、后灯光 ECU、座椅调整 ECU、车顶控制 ECU、空调控制器 ECU、组合仪表板 ECU</strong><span class="pt-mark">3.5分</span>；<br>• 每个车身功能节点完整画出 4 层结构：<code>CAN总线 ↔ CAN控制器 ↔ XX ECU ↔ 输入/输出接口 ↔ 开关量（空调/车顶/仪表为开关量、模拟量）</code><span class="pt-mark">2分</span>。<br><strong>三、车身/车门控制过程简述</strong><span class="pt-mark">3分</span>：<br>• 驾驶员按键产生开关量经输入接口/隔离电路送入本地 ECU（如左前门锁 ECU）→ 经 CAN 控制器与驱动器向中、低速 CAN 总线发送带优先级标识符的报文 → 其余车门/灯光 ECU 验收滤波接收后，由单片机经驱动电路与继电器驱动门锁/车窗电机动作，并将状态信号反馈回单片机形成闭环。'
          }
        ]
      },
      {
        key: 'analysis', title: '六、网络分析题（共 1 题，10 分）', hint: '结合三层架构、拓扑、介质与 OSI 互联设备分点作答',
        items: [
          {
            q: '某现代化制造工厂需建设一套工业控制网络：底层有两个同协议的现场控制网段（距离较远且需隔离各自网段内部通信流量），中层需汇总至车间级工业以太网供监视操作计算机与服务器实时监控，顶层需接入企业总部广域网实现远程调度管理。请结合分布式控制网络分层思想与 OSI 互联设备原理，给出合理的网络互联方案并说明理由。',
            pts: 10,
            ans: '<strong>1. 三层分布式架构划分</strong><span class="pt-mark">2分</span>：按三层工业控制网络划分为<strong>现场设备层</strong>（两个控制网段，面向传感器/执行器，强调智能容错与抗恶劣环境）、<strong>控制层</strong>（车间监控与控制器，强调实时性与确定性）、<strong>信息层</strong>（工厂服务器与总部广域网，数据量大、实时性要求低）。<br><strong>2. 同类型控制网段互联设备选型</strong><span class="pt-mark">2.5分</span>：底层两网段属<strong>同类型协议网段</strong>，若仅需延伸物理距离可选<strong>中继器（OSI L1 物理层）</strong>；但本题明确要求“隔离各自内部通信流量”，因此应选用<strong>网桥（OSI L2 数据链路层）</strong>，利用其 MAC 地址存储转发与信号包过滤功能，隔离故障链路并控制拥塞。<br><strong>3. 控制网段与上层以太网互联（异构互联）</strong><span class="pt-mark">3分</span>：现场控制网段与上层工业以太网属于<strong>不同通信协议的异构网络</strong>，必须采用<strong>网关（OSI L3–L7，网间协议转换器）</strong>，完成报文的接收、协议翻译、重新封装与跨网段转发。<br><strong>4. 车间以太网接入总部广域网</strong><span class="pt-mark">2.5分</span>：需连接不同网络/子网并跨广域网传输，应选用<strong>路由器（OSI L3 网络层）</strong>，基于 IP 逻辑地址与路由表执行路由选择和分组转发，并借助其安全与访问控制（防火墙）功能保护车间控制网安全。'
          }
        ]
      }
    ]
  },
  {
    id: 'B',
    title: '模拟卷 B · 通信与现场总线卷',
    subtitle: '深挖第2章差错/双工/效率 + 第3章三拓扑对比 + CAN远程测控设计',
    focus: '重点训练：CH2 带宽/两效率/双工/内外因/两类冗余/编码效率、CH3 三拓扑综述与 CSMA/CD 三退避算法、CH4 CAN 远程测控与单节点原理图。',
    groups: [
      {
        key: 'concept', title: '一、概念题（共 5 题，每题 3 分，共 15 分）', hint: '简明准确写出 PPT 核心定义',
        items: [
          { q: '1. 控制网络', pts: 3, ans: '又称网络化的控制，是将多个分散在生产现场、具有数字通信功能的测控仪表作为<strong>网络节点</strong>，采用公开规范的通信协议，以现场总线为纽带连接成相互沟通信息、共同完成自控任务的<strong>网络系统与控制系统</strong>。<span class="pt-mark">3分</span>（CH1 P9）' },
          { q: '2. 信道带宽与介质带宽', pts: 3, ans: '<strong>介质带宽</strong>：传输介质所能传输的信号频率范围<span class="pt-mark">1.5分</span>；<strong>信道带宽</strong>：信道容许通过的物理信号的频率范围，即最高与最低频率之差，取决于介质物理特性和通信设备电气特征<span class="pt-mark">1.5分</span>。（CH2 P24）' },
          { q: '3. 协议效率与通信效率', pts: 3, ans: '<strong>协议效率</strong>：所传输数据包中<strong>有效数据位与整个数据包长度</strong>的比值（%），衡量通信软件有效性<span class="pt-mark">1.5分</span>；<strong>通信效率</strong>：<strong>数据帧传输时间同用于发送报文的所有时间</strong>（含传输时间及竞用总线或等待令牌排队时间）之比<span class="pt-mark">1.5分</span>。（CH2 P20–21）' },
          { q: '4. 差错控制、差错检测与差错纠正', pts: 3, ans: '<strong>差错控制</strong>：数据通信中能发现或纠正差错、把差错限制在允许范围内的方法<span class="pt-mark">1分</span>；<strong>差错检测</strong>：报文中附冗余信息，接收端只发现错误不纠错<span class="pt-mark">1分</span>；<strong>差错纠正</strong>：报文带足够冗余信息，接收端能发现并自动纠正错误<span class="pt-mark">1分</span>。（CH2 P87）' },
          { q: '5. 中继器与网桥的核心区别', pts: 3, ans: '<strong>中继器</strong>工作在物理层，无智能，不处理报文内容，仅对信号整形放大再生以延长网段<span class="pt-mark">1.5分</span>；<strong>网桥</strong>工作在数据链路层，具更高智能，按 MAC 地址存储转发帧，能过滤信号包、隔离故障链路和控制拥塞<span class="pt-mark">1.5分</span>。（CH3_2 P46）' }
        ]
      },
      {
        key: 'short', title: '二、简述题（共 5 题，每题 5 分，共 25 分）', hint: '定义 + 核心机理 + 特点/举例',
        items: [
          { q: '1. 简述单工、半双工和全双工三种通信线路工作方式的定义与特点。', pts: 5, ans: '按数据在信道上的传输方向分为三类：①<strong>单工（Simplex）</strong>：单向通信，只能单方向传输而无反方向交互（如广播）<span class="pt-mark">1.5分</span>；②<strong>半双工（Half-duplex）</strong>：双向交替通信，双方都可发但不能同时发送和接收（如对讲机、基带总线网）<span class="pt-mark">1.5分</span>；③<strong>全双工（Full-duplex）</strong>：双向同时通信，双方可同时发送和接收信息，信道效率最高（如电话、交换以太网）<span class="pt-mark">2分</span>。（CH2 P76–79）' },
          { q: '2. 简述数据传输中产生差错的内因和外因，并说明哪一类是主要原因。', pts: 5, ans: '差错主要由噪声与线路失真引起：<br>①<strong>内因</strong>：信道固有的、持续存在的<strong>随机热噪声</strong>（引起孤立的<strong>随机差错</strong>，因设计保证高信噪比，出错较少），以及线路衰减、频相畸变、回音效应、邻线串扰<span class="pt-mark">2分</span>；<br>②<strong>外因</strong>：外界短暂原因（如闪电、开关跳火、强电磁场变化、电源波动）引起的<strong>冲击噪声</strong>，呈突发状，造成<strong>突发差错</strong><span class="pt-mark">2分</span>；<br>③<strong>主要原因</strong>：<strong>冲击噪声（突发差错）</strong>是传输中产生差错的主要原因，因其幅度大且无法仅靠提高信号幅度避免<span class="pt-mark">1分</span>。（CH2 P88–89）' },
          { q: '3. 简述两种基本的差错控制方法及其各自包含的具体实现方式。', pts: 5, ans: '分为两大类：<br>①<strong>在传输信息中附加冗余度（差错控制编码）</strong><span class="pt-mark">2.5分</span>：包括<strong>采用检错码</strong>（垂直/水平/矩阵奇偶校验、累加和、CRC，接收端检错后由发送端 ARQ 重发）与<strong>采用纠错码</strong>（汉明码、循环码等，接收端自动 FEC 纠错）；<br>②<strong>在传输方法中附加冗余度</strong><span class="pt-mark">2.5分</span>：包括<strong>回送</strong>（回送比较、回送校验字符，在发送端检错重发）与<strong>连发</strong>（并列传输、重复传输，在接收端检错重发）。（CH2 P91–92）' },
          { q: '4. 什么是差错控制编码？写出编码效率公式并结合实例加以说明。', pts: 5, ans: '<strong>定义与目的</strong>：发送前在信息位按规则附加一定冗余位构成码字，接收端校验信息位与冗余位关系以发现或纠正传输差错<span class="pt-mark">2分</span>。<br><strong>编码效率公式</strong>：<strong><i>R</i> = <i>k</i> / <i>n</i> = <i>k</i> / (<i>k</i> + <i>r</i>)</strong>（<i>k</i> 为信息位，<i>r</i> 为冗余位，<i>n</i> 为码字总长；<i>R</i> 越大信道有效利用率越高）<span class="pt-mark">1.5分</span>。<br><strong>实例</strong>：8 位二进制字符采用垂直奇偶校验（附加 1 位奇偶校验位），则 <i>k</i>=8, <i>r</i>=1, <i>n</i>=9，编码效率 <i>R</i> = 8/9 ≈ 88.9%<span class="pt-mark">1.5分</span>。（CH2 P93, P97, P101）' },
          { q: '5. 【手写笔记重点】什么是总线冲突？简述 CSMA/CD 的核心思想及三种坚持退避算法。', pts: 5, ans: '<strong>冲突</strong>：同一时刻多个节点同时向共享线路发信号，在线路上相互混淆遭破坏<span class="pt-mark">1分</span>。<br><strong>CSMA/CD 核心</strong>：载波监听多路访问/冲突检测，原则为<strong>“先听再讲，边听边讲”</strong><span class="pt-mark">1分</span>。<br><strong>三种坚持退避算法</strong>：①<strong>不坚持 CSMA</strong>：空闲则发；忙则不再听，等待一段随机时间再听<span class="pt-mark">1分</span>；②<strong>1-坚持 CSMA</strong>：空闲则发；忙则持续监听至空闲立即发，若冲突则等随机时间重试<span class="pt-mark">1分</span>；③<strong>P-坚持 CSMA</strong>：空闲以概率 <i>P</i> 发送（以 1−<i>P</i> 推迟）；忙则持续监听至空闲重复<span class="pt-mark">1分</span>。（CH3_1 P113–115）' }
        ]
      },
      {
        key: 'essay', title: '三、综述题（共 2 题，每题 12 分，共 24 分）', hint: '结合原理、分类、优缺点与工程应用展开',
        items: [
          { q: '1. 试全面综述数据通信中的差错控制技术（涵盖概念、差错类型与内外因、两类控制方法、ARQ 与 FEC 的比较以及编码效率）。', pts: 12, ans: '<strong>（1）差错控制基本概念</strong>：定义差错控制、差错检测（简单高速，工业广用）与差错纠正（复杂造价高）<span class="pt-mark">2分</span>。<br><strong>（2）内外因与三种差错类型</strong>：内因随机热噪声（随机差错）vs 外因冲击噪声（突发差错，主因）；按单位数据域错位分布分为单比特错、多比特（离散）错、突发错（≥2连续位）<span class="pt-mark">2.5分</span>。<br><strong>（3）两类基本方法</strong>：信息附加冗余度（检错码/纠错码）vs 传输方法附加冗余度（回送/连发）<span class="pt-mark">2.5分</span>。<br><strong>（4）ARQ 与 FEC 对比</strong>：ARQ 仅用检错码，需双向信道与发送缓冲区重发，编码效率高、设备简单，最常用；FEC 用纠错码，无需反向信道与重发缓冲、实时性好，但冗余位多、编码效率低、设备复杂（适用于单向或高实时场合）<span class="pt-mark">3分</span>。<br><strong>（5）编码效率</strong>：<i>R</i> = <i>k</i>/(<i>k</i>+<i>r</i>)，结合奇偶校验（8/9）说明检错能力与效率权衡<span class="pt-mark">2分</span>。（CH2 P87–97）' },
          { q: '2. 试综述控制网络按拓扑结构分类的三种主要形式（星型、环型、总线型），详细对比其结构特征、优缺点及典型访问机制。', pts: 12, ans: '<strong>（1）拓扑定义与三大分类</strong>：节点互联的几何形态与连接方式；常见为星型、环型、总线型（及树型）<span class="pt-mark">1.5分</span>。<br><strong>（2）星型拓扑（3.5分）</strong>：直连中央节点集中控制；优：管理/控制/故障隔离易、延迟短；缺：电缆贵、中央节点瓶颈/单点全网瘫、分布处理低。<br><strong>（3）环型拓扑（3.5分）</strong>：封闭物理环、单向传输、<strong>令牌控制</strong>；优：电缆短、易增删、简化路由、可用光纤、<strong>实时性好</strong>；缺：环接口要求高、单点故障全网瘫、查错难、轻载利用率低、节点多变慢。<br><strong>（4）总线型拓扑（3.5分）</strong>：共享公用干线、两端装<strong>终端电阻</strong>、广播式、<strong>CSMA/CD</strong>；优：费用低电缆少、无源可靠、易扩充、便广播；缺：距离有限、查错难、分布式竞争无严格实时性、站点需智能增开销。（CH3_1 P42–56）' }
        ]
      },
      {
        key: 'calc', title: '四、计算题（共 1 题，13 分）', hint: '完整竖式 + 冗余码 + 最终发送码字',
        items: [
          {
            q: '设待传送的二进制数据为 M = 1101011011，选用的 CRC 生成多项式对应除数 P = 10011（即 P(X) = X⁴+X+1）。请写出完整的模 2 除法竖式计算过程，求出帧检验序列（FCS / 余数 R）以及最终发送的完整 CRC 码字 T。',
            pts: 13,
            crcPreset: ['1101011011', '10011'],
            ans: '<strong>步骤 1（定 n 与补零）</strong><span class="pt-mark">2分</span>：P = <code>10011</code>（5位），故最高次幂 n = 4；在 M 后补 4 个 0 得被除数 <code>11010110110000</code>。<br><strong>步骤 2（模2除法竖式）</strong><span class="pt-mark">7分</span>：<pre class="crc-pre" style="margin:6px 0;">        1100001010   ← 商 Q(X)\n       ┌───────────────\n10011  │ 11010110110000   ← X^4·M(X)\n        10011\n        ─────\n         10011\n         10011\n         ─────\n              10110\n              10011\n              ─────\n                10100\n                10011\n                ─────\n                  1110   ← 余数 R（4位）</pre><strong>步骤 3（结果与验算）</strong><span class="pt-mark">4分</span>：<br>• 商 Q = <code>1100001010</code>；4 位余数（FCS）<strong>R = <code>1110</code></strong>；<br>• 最终发送的完整 CRC 码字 <strong>T = <code>11010110111110</code></strong>（接收端除以 10011 余 0000，验算通过）。（CH2 P118 原题）'
          }
        ]
      },
      {
        key: 'design', title: '五、设计题（共 1 题，13 分）', hint: '准确绘制现场总线逻辑结构原理方图，不堆砌无关图纸',
        items: [
          {
            q: '请绘制基于 CAN 现场总线的测控数据远程监控网络逻辑结构原理方图（实现远程浏览器/服务器通过以太网访问现场 CAN 测控节点），并绘制其中一个典型 CAN 网络节点的硬件结构原理方图。',
            pts: 13,
            jumpId: 'ch4-fb',
            ans: '<strong>一、CAN 远程测控网络逻辑结构方图（CH4 P31）</strong><span class="pt-mark">8分</span>：<br>• <strong>上层网络</strong>：画以太网干线，连接<strong>服务器</strong>与<strong>路由器</strong>，路由器经 <strong>Internet</strong> 连接远程<strong>浏览器</strong><span class="pt-mark">2.5分</span>；<br>• <strong>中间核心协议转换网关</strong>：画 <strong>TA7V05 可配置片上系统（或以太网/CAN 网关）</strong>，内部标出 <code>10/100M以太网MAC</code>（向上连以太网）、<code>CAN 2.0B</code>（向下连 CAN 总线）及 <code>I/O接口</code>（连其他工业控制应用）<span class="pt-mark">3分</span>；<br>• <strong>底层现场总线</strong>：画 <strong>CAN 总线</strong>，下方挂接 4 类现场测控节点：<strong>CAN节点(AI)、CAN节点(AO)、CAN节点(DI)、CAN节点(DO)</strong><span class="pt-mark">2.5分</span>。<br><strong>二、CAN 网络节点硬件结构原理方图（CH4 P81）</strong><span class="pt-mark">5分</span>：<br>• 上行通信链路：<code>CAN总线网络(双线) ↔ CAN总线驱动器 ↔ CAN总线控制器</code><span class="pt-mark">2分</span>；<br>• 中行控制输出链路：<code>CAN总线控制器 ↔ 单片机 → 驱动电路 → 继电器</code><span class="pt-mark">1.5分</span>；<br>• 下行状态反馈链路：<code>输入（状态信号） → 隔离电路 → 单片机</code><span class="pt-mark">1.5分</span>。'
          }
        ]
      },
      {
        key: 'analysis', title: '六、网络分析题（共 1 题，10 分）', hint: '从冲突机制、确定性与工业替代方案展开分析',
        items: [
          {
            q: '某高速自动化装配流水线要求底层多个 PLC 与伺服驱动器之间具备严格的周期性实时通信和确定性响应。工程师提议直接采用传统的共享式 CSMA/CD 总线以太网组网，遭到总工否决。请从介质访问控制机制、冲突退避特征及控制网络实时性要求角度分析被否决的原因，并给出两种可行的工业级替代方案。',
            pts: 10,
            ans: '<strong>1. 控制网络对实时性与确定性的本质要求</strong><span class="pt-mark">2分</span>：工业控制网络不同于普通信息网，核心要求是满足<strong>硬实时性</strong>和<strong>确定性（Deterministic）</strong>，不仅逻辑正确，还必须在严格时限内完成数据刷新与互锁动作。<br><strong>2. 传统 CSMA/CD 被否决的技术原因</strong><span class="pt-mark">4分</span>：①CSMA/CD 属于<strong>随机争用型访问方式</strong>（先听再讲、边听边讲），多节点并发发送会产生<strong>总线冲突</strong>；②当网络负载加重时（特别是 1-坚持算法），碰撞概率急剧上升，节点需反复执行<strong>随机退避等待</strong>，导致传输延迟不可预测（<strong>非确定性</strong>），严重时甚至造成通信拥塞瘫痪，无法保证控制帧按时到达。<br><strong>3. 两种可行的工业替代方案</strong><span class="pt-mark">4分</span>：<br>• <strong>方案一（受控确定型 MAC）</strong>：采用<strong>令牌环（Token-Ring）或令牌传递总线（Token-Passing Bus）</strong>，谁持有令牌谁发报，任何时刻无冲突，最大等待时间可精确计算；或采用<strong>时分复用（TDM）</strong>；<br>• <strong>方案二（CAN 非破坏性仲裁 + 分层隔离）</strong>：底层采用 <strong>CAN 总线</strong>，依据报文优先级进行<strong>非破坏性总线仲裁</strong>，高优先级控制报文零延迟抢占，重载不瘫痪；同时按三层分布式网络将大数据非实时任务剥离至上层以太网信息层。'
          }
        ]
      }
    ]
  },
  {
    id: 'C',
    title: '模拟卷 C · OSI与CAN拔高卷',
    subtitle: '专攻手写笔记补漏点：OSI分层+CAN动力/前灯光+多项式转二进制CRC',
    focus: '拔高查漏：波特率换算、香农公式与带宽失真、TDM/STDM、CAN两层参考模型、多项式形式CRC（含两位前导0！）、强干扰车间误码诊断。',
    groups: [
      {
        key: 'concept', title: '一、概念题（共 5 题，每题 3 分，共 15 分）', hint: '精准命中易混概念关键词',
        items: [
          { q: '1. 现场总线系统', pts: 3, ans: '以测控设备作为网络节点、双绞线等为传输介质，按公开规范协议在现场设备间及与远程监控机间实现数字传输与信息交换的控制系统；它既是开放的<strong>数据通信系统、网络系统</strong>，又是由现场设备实现完整控制功能的<strong>全分布控制系统</strong>。<span class="pt-mark">3分</span>（CH1 P7）' },
          { q: '2. 曼彻斯特编码', pts: 3, ans: '一种常用的数字-数字编码，规则是<strong>每比特时钟周期的 1/2 处都有跳变</strong>，该跳变既代表本地时钟又代表数据取值（高→低跳变代表“1”，低→高跳变代表“0”）；自带同步时钟，缺点是效率较低（带宽加倍）。<span class="pt-mark">3分</span>（CH2 P37）' },
          { q: '3. ARQ 与 FEC', pts: 3, ans: '<strong>ARQ（自动请求重发）</strong>：接收端用检错码发现差错后，通过反向信道通知发送端重发直至正确收到<span class="pt-mark">1.5分</span>；<strong>FEC（前向纠错）</strong>：用纠错码使接收端不仅发现差错还能定位并自动纠正，无需重发<span class="pt-mark">1.5分</span>。（CH2 P94）' },
          { q: '4. 分布式控制系统（DCS / TDCS）', pts: 3, ans: '又称集散控制系统，是以微处理器为核心，综合利用 <strong>4C 技术</strong>（控制 Control、计算机 Computer、通信 Communication、CRT 显示）对生产过程进行集中监视操作管理和分散控制的新型系统；主要特点为<strong>集中管理、分散控制</strong>。<span class="pt-mark">3分</span>（CH5 P9）' },
          { q: '5. 网络的拓扑结构（物理拓扑）', pts: 3, ans: '指网络中<strong>各个节点相互连接的方法和形式</strong>（几何连接形态），常见的物理拓扑有星型、树型、环型和总线型。<span class="pt-mark">3分</span>（CH3_1 P42）' }
        ]
      },
      {
        key: 'short', title: '二、简述题（共 5 题，每题 5 分，共 25 分）', hint: '结合公式、原理或分类要点完整作答',
        items: [
          { q: '1. 简述信道带宽、信号有效带宽与波形失真的关系，并写出香农信道容量公式及其主要结论。', pts: 5, ans: '<strong>带宽与失真</strong>：介质只能无失真传输有效带宽在其介质带宽内的信号；若<strong>介质/信道带宽小于信号有效带宽</strong>，波形将产生畸变失真；传输速率越高，信号有效带宽越大，对介质带宽要求越高<span class="pt-mark">2分</span>。<br><strong>香农公式</strong>：<strong><i>C</i> = <i>W</i> · log<sub>2</sub>(1 + <i>S</i>/<i>N</i>)</strong>（bps）<span class="pt-mark">1.5分</span>。<br><strong>结论</strong>：①提高信噪比 <i>S</i>/<i>N</i> 可增容量；②增大带宽 <i>W</i> 不能无限增容量（因噪声功率 <i>N</i>=<i>Wn</i><sub>0</sub> 随之增大）；③容量一定时，带宽与信噪比可相互弥补<span class="pt-mark">1.5分</span>。（CH2 P25–27）' },
          { q: '2. 某调制解调器信号波特率为 1600 Baud，采用 3DPSK（8种相移状态）调制，求其有效数据传输速率（比特率）；若改用 16 状态 QAM 调制，速率变为多少？', pts: 5, ans: '根据比特率与波特率关系公式：<strong><i>C</i> = <i>B</i> · log<sub>2</sub><i>N</i></strong><span class="pt-mark">2分</span>。<br>① 3DPSK 有 <i>N</i> = 8 种状态，log<sub>2</sub>8 = 3，故 <i>C</i><sub>1</sub> = 1600 × 3 = <strong>4800 bps</strong><span class="pt-mark">1.5分</span>；<br>② 16 状态 QAM 有 <i>N</i> = 16，log<sub>2</sub>16 = 4，故 <i>C</i><sub>2</sub> = 1600 × 4 = <strong>6400 bps</strong><span class="pt-mark">1.5分</span>。（CH2 P18, P43–44）' },
          { q: '3. 简述时分复用（TDM）访问控制方式的原理，并比较同步时分复用与异步（统计）时分复用的区别。', pts: 5, ans: '<strong>原理</strong>：将物理信道按时间划分为若干时间片，轮流分配给多路信号，使各路信号在时间上不重叠地共享线路<span class="pt-mark">2分</span>。<br><strong>区别</strong>：①<strong>同步时分复用</strong>为每个节点固定分配相等时间片，节点无数据发送时该时间片空闲，造成<strong>带宽浪费</strong><span class="pt-mark">1.5分</span>；②<strong>异步/统计时分复用（STDM）</strong>根据发送节点统计情况<strong>动态分配时间片</strong>（可采用变长时间片），大幅减少信道资源浪费<span class="pt-mark">1.5分</span>。（CH3_1 P119–123）' },
          { q: '4. 【手写笔记重点】简述 OSI 参考模型中物理层、数据链路层、网络层、传输层各自的核心功能及对应的数据传输单元。', pts: 5, ans: '①<strong>物理层（比特流）</strong>：利用传输介质提供物理连接，实现原始比特流透明传输，处理机械/电气/功能/过程特性<span class="pt-mark">1.25分</span>；<br>②<strong>数据链路层（帧 Frame）</strong>：建立相邻节点无差错链路，完成成帧、差错控制、MAC 物理地址寻址、流量控制和接入控制<span class="pt-mark">1.25分</span>；<br>③<strong>网络层（数据包/分组）</strong>：实现逻辑地址(IP)寻址、路由选择、流量控制与拥塞控制、异种网络互联<span class="pt-mark">1.25分</span>；<br>④<strong>传输层（数据段）</strong>：连接资源子网与通信子网，提供源到目标的“端到端”透明可靠数据传输<span class="pt-mark">1.25分</span>。（CH3_2 P19–34）' },
          { q: '5. 【手写笔记重点】简述典型三层结构分布式工业控制网络的三个层次及其各自的通信特点与典型设备。', pts: 5, ans: '①<strong>信息层（最上层）</strong>：数据量大、高速链路、<strong>实时性要求不高</strong>；连 PC、操作员站、数据库、经网关连 Internet<span class="pt-mark">1.5分</span>；<br>②<strong>控制层（中间层）</strong>：较高速率、<strong>高实时性且通信确定可重复</strong>（I/O实时刷新、互锁）；连 PLC、控制器、HMI，经网关连信息层<span class="pt-mark">2分</span>；<br>③<strong>现场设备层（最底层）</strong>：速度不苛求、具一定智能容错、经济易增删、<strong>适应恶劣现场</strong>；连传感器、开关、变送器，经扫描器或网关传至控制层<span class="pt-mark">1.5分</span>。（CH5 P20–23）' }
        ]
      },
      {
        key: 'essay', title: '三、综述题（共 2 题，每题 12 分，共 24 分）', hint: '全面、有条理、重对比',
        items: [
          { q: '1. 试全面比较控制网络中常见的两类介质访问控制方式：随机访问（CSMA/CD）与受控访问（令牌环、令牌传递总线）的工作原理、优缺点及适用场景。', pts: 12, ans: '<strong>（1）MAC 分类总览</strong>：介质访问控制协调多设备共享线路顺序，分为<strong>随机访问</strong>（争用型）和<strong>受控访问</strong>（确定型）<span class="pt-mark">1.5分</span>。<br><strong>（2）随机访问——CSMA/CD（4.5分）</strong>：无预定通信时间，节点按“先听再讲、边听边讲”争用总线，检测到冲突即退避重发（含不坚持、1-坚持、P-坚持三种算法）；<strong>优点</strong>：协议简、轻载延迟小效率高；<strong>缺点</strong>：重载冲突剧增、延迟不可预测（非确定性）；<strong>适用</strong>：办公以太网、非强实时信息层。<br><strong>（3）受控访问——令牌方式（4.5分）</strong>：按顺序传递令牌，谁获令牌谁发报，任何时刻仅一节点发报、<strong>无冲突</strong>。分为<strong>令牌环</strong>（物理环形单向循环）与<strong>令牌传递总线</strong>（物理总线，节点按先行站 PS/后继站 NS 组成逻辑环，物理与逻辑位置无关）；<strong>优点</strong>：确定性好、重载不瘫痪、实时性强；<strong>缺点</strong>：轻载时传递令牌有额外开销、维护令牌复杂；<strong>适用</strong>：强实时工业现场总线与控制层。<br><strong>（4）总结选型原则</strong>：信息层/轻载大文件优先 CSMA/CD 或交换以太网；控制层/强实时短帧优先令牌、TDM 或 CAN 优先级仲裁<span class="pt-mark">1.5分</span>。（CH3_1 P111–118）' },
          { q: '2. 结合传统模拟控制系统与现代现场总线控制系统的架构差异，全面论述现场总线技术为何成为工业控制网络的发展趋势，并指出其当前面临的主要挑战。', pts: 12, ans: '<strong>（1）传统模拟控制系统的局限</strong>：采用一对一点对点接线（4~20mA 模拟量 / 24VDC 开关量），需要大量电缆、控制室机柜与 A/D、D/A 转换模块，随系统规模扩大布线与维护成本剧增，抗干扰与扩展性差<span class="pt-mark">2.5分</span>。<br><strong>（2）现场总线的结构与技术革新</strong>：以一根总线连接多台智能现场设备（双向串行多节点数字通信），控制功能下放实现彻底分散控制，一对线同时传多参数与供电；具备开放性、互可操作/互用性、智能化自治、高度分散性与恶劣环境适应性（本质安全防爆）五大技术特征<span class="pt-mark">4.5分</span>。<br><strong>（3）综合经济与管控效益</strong>：节省硬件、安装与维护成本，赋予用户系统集成主动权，提高准确性与可靠性，且作为企业网络底层（FCS）与 MES、ERP 无缝衔接实现管控一体化<span class="pt-mark">2.5分</span>。<br><strong>（4）面临挑战与劣势</strong>：①网络通信引入<strong>传输延迟、瞬时错误、丢包与次序错乱</strong>，破坏传统控制确定性；②多种总线标准并存（40多种开放总线），异构互联仍需网关协议转换<span class="pt-mark">2.5分</span>。（CH1 P13–28, P31）' }
        ]
      },
      {
        key: 'calc', title: '四、计算题（共 1 题，13 分）', hint: '先由多项式写出正确二进制系数（缺项补0！），再列完整模2除法竖式',
        items: [
          {
            q: '已知发送信息多项式为 M(X) = X⁷ + X⁵ + X⁴ + X² + X，CRC 生成多项式为 P(X) = X⁴ + X³ + 1。请将其转换为二进制码，写出完整的模 2 除法竖式过程，求出 4 位冗余校验码 R 及最终发送的完整码字 T。',
            pts: 13,
            crcPreset: ['10110110', '11001'],
            ans: '<strong>步骤 1（多项式转二进制，缺项补0！）</strong><span class="pt-mark">3分</span>：<br>• M(X) = X⁷+0·X⁶+X⁵+X⁴+0·X³+X²+X+0·1 → <strong>M = <code>10110110</code></strong>（8位）；<br>• P(X) = X⁴+X³+0·X²+0·X+1 → <strong>P = <code>11001</code></strong>（5位，故 n = 4）；<br>• 被除数 X⁴·M(X) = <code>101101100000</code>。<br><strong>步骤 2（完整模2除法竖式）</strong><span class="pt-mark">6分</span>：<pre class="crc-pre" style="margin:6px 0;">        11010010   ← 商 Q(X)\n       ┌─────────────\n11001  │ 101101100000   ← X^4·M(X)\n        11001\n        ─────\n         11111\n         11001\n         ─────\n           11010\n           11001\n           ─────\n              11000\n              11001\n              ─────\n                0010   ← 余数 R（严格4位，高位补两个0！）</pre><strong>步骤 3（最终结论）</strong><span class="pt-mark">4分</span>：<br>• 商 Q = <code>11010010</code>；4 位余数 <strong>R = <code>0010</code></strong>（R(X) = X，⚠️ 高位必须补足两个 0！）；<br>• 最终完整发送码字 <strong>T = <code>101101100010</code></strong>（接收端除以 11001 余 0000，验算通过）。'
          }
        ]
      },
      {
        key: 'design', title: '五、设计题（共 1 题，13 分）', hint: '精准绘制动力系统节点图 + 前灯光节点结构原理图',
        items: [
          {
            q: '请绘制典型轿车高速 CAN 动力系统网络节点图（CH4 P78）以及前灯光网络节点结构原理图（CH4 P79），并简述为何动力系统必须使用高速 CAN 总线。',
            pts: 13,
            jumpId: 'ch4-car',
            ans: '<strong>一、动力系统网络节点图要点（CH4 P78）</strong><span class="pt-mark">6分</span>：<br>• 中间画<strong>双线高速 CAN 总线</strong> + <strong>两端终端电阻</strong><span class="pt-mark">1分</span>；<br>• 挂接<strong>中央控制器 ECU</strong> + 9 个动力安全节点：上排 <strong>整车控制、发动机、ABS、ASR ECU</strong>；下排 <strong>变速箱、撞车监测、悬挂系统、牵引力、安全气囊 ECU</strong>（每个节点含 CAN控制器 / ECU / 输入输出接口 / 开关量[ASR、牵引力、安全气囊含模拟量]）<span class="pt-mark">5分</span>。<br><strong>二、前灯光网络节点结构原理图要点（CH4 P79）</strong><span class="pt-mark">4分</span>：<br>• 输出控制链：<code>前灯光(ECU) → 驱动电路 → 继电器 → [转向灯 / 远光灯 / 近光灯 / 雾灯]</code><span class="pt-mark">2.5分</span>；<br>• 状态反馈链：<code>输入(状态信号) → 隔离电路 → 前灯光(ECU)</code><span class="pt-mark">1.5分</span>。<br><strong>三、动力系统采用高速 CAN 的原因</strong><span class="pt-mark">3分</span>：<br>• 发动机、ABS、安全气囊、撞车监测等关乎行车安全，对<strong>通信实时性与响应速度要求极高</strong>；高速 CAN 最高速率可达 1Mbps，且采用<strong>非破坏性优先级仲裁</strong>与短帧结构，确保最高优先级安全报文可在 134μs 内无延迟传输，抗干扰强、出错率极低。'
          }
        ]
      },
      {
        key: 'analysis', title: '六、网络分析题（共 1 题，10 分）', hint: '结合第二章噪声、传输方式、介质、带宽与差错控制综合诊断',
        items: [
          {
            q: '某钢铁冶炼车间存在大功率变频器、频繁开关跳火和强电磁场干扰。车间中控室与 600 米外的现场测控站原本尝试采用并行电缆直连传输，结果数据严重错乱、误码率远高于 10⁻⁶。请系统诊断出错的根本原因，并从传输方式、传输介质、信号编码及差错控制四个维度提出完整改造方案。',
            pts: 10,
            ans: '<strong>1. 故障根本原因诊断</strong><span class="pt-mark">2.5分</span>：<br>• ①<strong>并行传输致命缺陷</strong>：600 米远距离下并行多芯电缆存在严重信道间电容感应与时序偏斜，不支持长距离传输；<br>• ②<strong>外因冲击噪声</strong>：大功率变频器、开关跳火与强电磁场产生大幅度<strong>冲击噪声</strong>，引发连续多位的<strong>突发差错</strong>（主要差错源）；普通电缆无屏蔽抗干扰差。<br><strong>2. 传输方式改造</strong><span class="pt-mark">1.5分</span>：放弃并行，改为<strong>串行传输</strong>（单信道、成本低、支持长距离可靠传输）。<br><strong>3. 传输介质改造</strong><span class="pt-mark">2分</span>：首选<strong>光导纤维（光纤）</strong>，完全不受外界电磁干扰与噪声影响，衰减极小、误码率可低于 10⁻¹⁰；若预算受限次选<strong>屏蔽双绞线（STP）+ 规范接地</strong>，并保证介质带宽 ≥ 信号有效带宽以防失真。<br><strong>4. 信号与差错控制改造</strong><span class="pt-mark">4分</span>：采用<strong>差分/双极性数字传输</strong>（减少直流分量、提升抗共模干扰）；采用漏检率极低的 <strong>CRC 循环冗余码</strong>（可检所有奇数错、双比特错及 ≤ 校验位长的突发错）配合 <strong>ARQ 自动请求重发</strong>实现可靠传输（若为单向极高实时控制环节则改用 FEC 前向纠错码）。'
          }
        ]
      }
    ]
  },
  {
    id: 'D',
    title: '模拟卷 D · 压轴综合冲刺卷',
    subtitle: '全面扫盲查漏：编码+接收端检错双问CRC + 网关互联/三层设计 + 汽车混合网分析',
    focus: '考前最后一刷：覆盖收发器/帧同步/基带宽带/ASK·FSK·PSK/PCM/CAN差分电平/DCS四级框图/双问CRC/企业网关与三层设计/汽车混合网络综合分析。',
    groups: [
      {
        key: 'concept', title: '一、概念题（共 5 题，每题 3 分，共 15 分）', hint: '精准扫盲高频概念',
        items: [
          { q: '1. 收发器（Transceiver）', pts: 3, ans: '将接收器、发送器组合在一起，借助公用电器部件同时具备发送和接收通信信号功能的装置；<strong>现场总线系统中的网络节点一般均作为收发器</strong>。<span class="pt-mark">3分</span>（CH2 P12）' },
          { q: '2. 基带传输与宽带传输', pts: 3, ans: '<strong>基带传输</strong>：基本不改变数据信号频率，直接按原样传送数字基带信号，不采用调制（局域网/控制网常用）<span class="pt-mark">1.5分</span>；<strong>宽带传输</strong>：速率更高（可达 0~400Mbps），可划分为多条基带信道同时传输数据、语音、图像等多媒体信号<span class="pt-mark">1.5分</span>。（CH2 P81, P84）' },
          { q: '3. 帧同步（Frame Synchronous）', pts: 3, ans: '数据帧是按规范约定将数据组织成组的结构形式；帧同步指收发双方按<strong>帧头帧尾的特征标志</strong>实行同步的工作方式，将数据帧作为整体同步，是<strong>工业数据通信中通常采用的同步方式</strong>。<span class="pt-mark">3分</span>（CH2 P74）' },
          { q: '4. 检错码与纠错码', pts: 3, ans: '同属差错控制编码：<strong>检错码</strong>指能自动发现传输差错的编码（如奇偶校验、CRC，配合 ARQ 使用）<span class="pt-mark">1.5分</span>；<strong>纠错码</strong>指不仅能发现差错而且能确定出错位置并自动纠正的编码（如海明码，配合 FEC 使用）<span class="pt-mark">1.5分</span>。（CH2 P94）' },
          { q: '5. 路由器与交换机的核心区别', pts: 3, ans: '二者都能转发数据包并分段/合并网络；核心区别在于：①<strong>交换机</strong>主要工作在第2层，按 <strong>MAC 地址</strong>转发帧，多用于连接同种协议网段<span class="pt-mark">1.5分</span>；②<strong>路由器</strong>工作在第3层，按 <strong>IP 地址</strong>寻径转发，可连接不同网络协议的网段且具备路由选择与安全访问控制功能<span class="pt-mark">1.5分</span>。（CH3_2 P71）' }
        ]
      },
      {
        key: 'short', title: '二、简述题（共 5 题，每题 5 分，共 25 分）', hint: '分条作答，直击采分关键词',
        items: [
          { q: '1. 简述数字数据的模拟信号编码（调制）的三种基本方式，以及模拟数据数字化（PCM 脉码调制）的三个步骤。', pts: 5, ans: '<strong>三种基本数字调制方式</strong>（针对正弦载波三要素）：①<strong>移幅键控 ASK（调幅）</strong>；②<strong>移频键控 FSK（调频）</strong>；③<strong>移相键控 PSK（调相）</strong><span class="pt-mark">2.5分</span>。<br><strong>PCM 数字化三步骤</strong>（基于采样定理 <i>F</i><sub>s</sub> ≥ 2<i>F</i><sub>max</sub>）：①<strong>采样</strong>（按时间间隔测模拟信号幅值）；②<strong>量化</strong>（将采样幅值分级取整）；③<strong>编码</strong>（将量化整数值用二进制数码表示）<span class="pt-mark">2.5分</span>。（CH2 P39, P47）' },
          { q: '2. 简述传输差错的三种类型，以及循环冗余码（CRC）在理论上具备哪三条检错能力？', pts: 5, ans: '<strong>三种传输差错类型</strong>（按单位数据域错位个数与分布）：①<strong>单比特错误</strong>（仅1位错）；②<strong>多比特/离散错误</strong>（1个以上不连续位错）；③<strong>突发错误</strong>（2个或以上连续位错）<span class="pt-mark">2分</span>。<br><strong>CRC 三条检错能力</strong>：①可检测出<strong>所有奇数位错</strong>；②可检测出<strong>所有双比特错</strong>；③可检测出<strong>所有 ≤ 校验位长度的突发错</strong><span class="pt-mark">3分</span>。（CH2 P90, P115）' },
          { q: '3. 简述网络常见的四种分类方式及其各自包含的主要类别。', pts: 5, ans: '①<strong>按分布范围和互联距离</strong>：局域网(LAN)、城域网(MAN)、广域网(WAN)、互联网(INT)<span class="pt-mark">1.25分</span>；<br>②<strong>按交换功能</strong>：电路交换网、报文交换网、分组交换网<span class="pt-mark">1.25分</span>；<br>③<strong>按使用者</strong>：公用网、专用网<span class="pt-mark">1分</span>；<br>④<strong>按网络拓扑结构（重点）</strong>：星型、树型、环型、总线型<span class="pt-mark">1.5分</span>。（CH3_1 P28–42）' },
          { q: '4. 简述 CAN 总线的通信参考模型分层及其差分位电平（显性位与隐性位）的定义。', pts: 5, ans: '<strong>通信参考模型</strong>：CAN 遵循 OSI 模型但仅划分为底层两层——<strong>物理层</strong>与<strong>数据链路层</strong>（含<strong>逻辑链路控制子层 LLC</strong> 与<strong>介质访问控制子层 MAC</strong>），应用层由微控制器实现；废除站地址，改用 11 位/29 位数据块标识符编码<span class="pt-mark">2.5分</span>。<br><strong>差分位电平</strong>：以 CANH 与 CANL 两线差分电压表示逻辑：①<strong>显性位（逻辑 0）</strong>：<i>V</i><sub>CANH</sub>=3.5V, <i>V</i><sub>CANL</sub>=1.5V（差值约 2V）；②<strong>隐性位（逻辑 1）</strong>：<i>V</i><sub>CANH</sub>=<i>V</i><sub>CANL</sub>=2.5V（差值近似 0）；同时发送时<strong>显性覆盖隐性</strong>（0与1结果为0），总线两端接 120Ω 终端电阻<span class="pt-mark">2.5分</span>。（CH4 P10–16）' },
          { q: '5. 简述分布式控制系统（DCS）的典型四级层次结构及现场总线控制系统与上层网络互联的三种方式。', pts: 5, ans: '<strong>DCS 四级结构（CH5 P10 & P15）</strong>：自底向上为<strong>现场直接控制级（现场级/Fnet）→ 生产过程监控级（控制级/Cnet 与监控级/Snet）→ 生产制造执行级 → 综合管理级（管理级/Mnet）</strong><span class="pt-mark">2分</span>。<br><strong>现场总线与上层网三种联结方式（CH1 P28）</strong>：①采用<strong>专用网关</strong>完成协议转换，将控制网段连至以太网；②将现场总线网卡和以太网卡都插入工业 PC 的 <strong>PCI 插槽</strong>，在 PC 内交换数据；③将 <strong>Web 服务器</strong>直接置入 PLC 或现场控制设备，借浏览器动态交互<span class="pt-mark">3分</span>。' }
        ]
      },
      {
        key: 'essay', title: '三、综述题（共 2 题，每题 12 分，共 24 分）', hint: '系统归纳，层次分明',
        items: [
          { q: '1. 试全面综述数据通信中的数据传输方式（串行/并行、同步/异步）与通信线路工作方式（单工/半双工/全双工）的概念、特点及典型应用场景。', pts: 12, ans: '<strong>（1）串行 vs 并行传输（4分）</strong>：串行逐位单线传输（需并-串/串-并转换），速度低、成本低、支持长距离，计算机与控制网络普遍采用；并行多线同时成组传输，速度快、成本高、受电容感应限制仅用于计算机内部短距离总线。<br><strong>（2）同步 vs 异步传输（4分）</strong>：同步传输所有设备共用时钟，适合高速、短距离通信，需时钟专线且长距离代价高易受干扰；异步传输各设备独立时钟（频率一致、误差受控），靠字符起始/停止位或帧头帧尾标志实现同步，易于实现、对收发器要求低，但增加附加位开销。<br><strong>（3）单工 / 半双工 / 全双工（4分）</strong>：单工仅单向通信无反向交互；半双工双向交替通信（不可同时发收，常见于基带总线）；全双工双向同时发收（效率最高，如电话 FSK 分频、交换式以太网）。（CH2 P60–79）' },
          { q: '2. 试全面综述控制网络与计算机网络中五类主要互联设备（中继器、网桥、交换机、路由器、网关）所在的 OSI 层级、核心工作原理及在工业控制网络中的协同分工。', pts: 12, ans: '<strong>（1）中继器（L1 物理层）</strong><span class="pt-mark">2分</span>：信号再生器（非简单放大器），对衰减信号整形放大复制并转发至下一同类型网段，用于延伸传输距离。<br><strong>（2）网桥（L2 数据链路层）</strong><span class="pt-mark">2分</span>：存储转发帧，按 MAC 地址过滤信号包、隔离故障链路并控制拥塞，用于互联同类型控制网段。<br><strong>（3）交换机（L2 为主，三层含路由）</strong><span class="pt-mark">2.5分</span>：具 MAC 地址学习功能与高速背板矩阵，实现端口间点对点并发传输，避免无效广播；三层交换机可基于 IP 线速交换并划分 VLAN。<br><strong>（4）路由器（L3 网络层）</strong><span class="pt-mark">2.5分</span>：依据 IP 地址与路由表（RIP/OSPF/BGP）执行路由选择与分组转发，连接不同网络/子网，提供安全与访问控制。<br><strong>（5）网关（L3–L7，传输/应用层）</strong><span class="pt-mark">3分</span>：网间协议转换器，通过双微处理器/翻译机制实现<strong>异构型网络互联</strong>（不同协议/报文重组），是连接底层现场总线网段与上层工业以太网、实现三层分布式控制网络贯通的核心枢纽。（CH3_2 P41–71）' }
        ]
      },
      {
        key: 'calc', title: '四、计算题（共 1 题，13 分）', hint: '包含【发送端编码】与【接收端差错校验】双问，均需完整竖式！',
        items: [
          {
            q: '设发送端待发二进制信息位 M = 10110011，CRC 生成多项式为 P(X) = X³ + X² + 1（除数 P = 1101）。<br>（1）请写出完整模 2 除法竖式，求 3 位冗余码 R 及完整发送码字 T（8 分）；<br>（2）若该码字在信道传输中受干扰，接收端实际收到 T\' = 10111011100（第 5 位出错），请写出接收端的模 2 除法校验竖式，并说明接收端如何判定传输有错（5 分）。',
            pts: 13,
            crcPreset: ['10110011', '1101'],
            ans: '<strong>（1）发送端编码计算（8分）</strong>：<br>• n = 3，补 3 个 0 得被除数 <code>10110011000</code><span class="pt-mark">1分</span>；<pre class="crc-pre" style="margin:6px 0;">       11001100   ← 商 Q(X)\n      ┌────────────\n1101  │ 10110011000   ← X^3·M(X)\n       1101\n       ────\n        1100\n        1101\n        ────\n           1011\n           1101\n           ────\n            1100\n            1101\n            ────\n               100   ← 3位余数 R</pre>• 得 3 位冗余码 <strong>R = <code>100</code></strong><span class="pt-mark">5分</span>，完整发送码字 <strong>T = <code>10110011100</code></strong><span class="pt-mark">2分</span>。<br><strong>（2）接收端差错校验（5分）</strong>：<pre class="crc-pre" style="margin:6px 0;">       11000010   ← 商\n      ┌────────────\n1101  │ 10111011100   ← 接收码字 T\'\n       1101\n       ────\n        1101\n        1101\n        ────\n             1110\n             1101\n             ────\n               110   ← 余数 ≠ 000！</pre>• 因接收端除以 1101 所得余数为 <strong><code>110 ≠ 000</code></strong>，故判定该帧在传输过程中<strong>发生了差错</strong>（丢弃错帧，若采用 ARQ 则请求发送端重发）<span class="pt-mark">5分</span>。'
          }
        ]
      },
      {
        key: 'design', title: '五、设计题（共 1 题，13 分）', hint: '精准绘制网段互联图与三层架构图',
        items: [
          {
            q: '请绘制“通过网关与网桥连接现场总线控制网段与上层以太网”的逻辑结构原理方图（CH1 P29），并绘制典型三层结构分布式工业控制网络架构图（CH5 P20），标明各层名称及层间连接设备。',
            pts: 13,
            jumpId: 'ch4-fb',
            ans: '<strong>一、网关/网桥连接控制网段与上层以太网图（CH1 P29）</strong><span class="pt-mark">7分</span>：<br>• 上层画<strong>以太网段</strong>，挂接 <strong>Server（服务器）</strong>与<strong>监视操作计算机</strong><span class="pt-mark">2分</span>；<br>• 中间画<strong>网关/控制器</strong>向下连接两条现场<strong>控制网段</strong><span class="pt-mark">2.5分</span>；<br>• 左侧控制网段下方通过<strong>网桥</strong>扩展连接同类型子控制网段，体现“异构用网关、同构用网桥”原则<span class="pt-mark">2.5分</span>。<br><strong>二、三层结构分布式工业控制网络架构图（CH5 P20–23）</strong><span class="pt-mark">6分</span>：<br>• 自顶向下画三条独立总线层并标注名称：①<strong>信息层</strong>（以太网，PC/服务器/操作员站）→ 经<strong>网关/路由器</strong>连 → ②<strong>控制层</strong>（PLC/控制器/HMI）→ 经<strong>扫描器/现场总线网关</strong>连 → ③<strong>现场设备层</strong>（传感器/开关/变送器/执行器）<span class="pt-mark">6分</span>。'
          }
        ]
      },
      {
        key: 'analysis', title: '六、网络分析题（共 1 题，10 分）', hint: '结合 CH4 汽车多网段分层、网关、CAN 特性与 LIN 子网综合分析',
        items: [
          {
            q: '现代中高档轿车内部包含发动机/ABS/安全气囊、四门车窗门锁/前后灯光/空调以及收音机/导航/车载电视等数十个 ECU。请分析：为什么不能将全部 ECU 简单挂接在同一条 CAN 总线上？现代轿车是如何分层组网、解决跨网通信、降低车门低速部件成本并保障总线电气可靠性的？',
            pts: 10,
            ans: '<strong>1. 不宜共用单条 CAN 总线的原因</strong><span class="pt-mark">2.5分</span>：①各类业务实时性差异悬殊（动力安全需高速 ≤1Mbps/微秒级响应，而车门娱乐仅需低速），混挂会导致大量非关键报文挤占带宽、增加总线负载与仲裁冲突；②单条 CAN 网段驱动节点数受限，且故障隔离能力差（娱乐故障不应波及刹车/发动机安全）。<br><strong>2. 分速率多网段组网与中央网关协同</strong><span class="pt-mark">3分</span>：按实时性划分为<strong>高速 CAN（动力系统）</strong>、<strong>中/低速 CAN（车身系统）</strong>、<strong>低速 CAN（娱乐系统）</strong>（多媒体还可配高速 MOST/IEEE1394b）；由<strong>中央控制器 ECU（带网关功能）</strong>实现跨网段协议/速率转换与数据共享（如车速从高速动力网传至中低速车身组合仪表）。<br><strong>3. 降低车门等低速节点成本（CAN-LIN 分层）</strong><span class="pt-mark">2分</span>：对性能要求不高的车门锁、电动窗、后视镜等部件，可在 CAN 下层引入低成本单主多从串行总线 <strong>LIN（汽车 A 类网）</strong>，经 <strong>CAN-LIN 网关</strong>接入车身 CAN 网。<br><strong>4. 电气与通信可靠性保障</strong><span class="pt-mark">2.5分</span>：CAN 采用<strong>差分双绞线传输</strong>（抗汽车强电磁干扰）、总线两端接 <strong>120Ω 终端电阻</strong>抑制信号反射、<strong>非破坏性优先级仲裁</strong>保高危报文优先、短帧结构 + <strong>15位 CRC 校验</strong>及故障节点自动脱离功能确保极低出错率。'
          }
        ]
      }
    ]
  }
];
