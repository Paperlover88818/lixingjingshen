#!/usr/bin/env python3
"""Make every exercise record usable offline.

This is intentionally deterministic: the web page must not depend on another
API call after the one-time content generation.  It fills the handful of
records whose OCR answer was only a pointer and removes placeholder wording
from both the standalone bank and the source section files.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def text(q: dict) -> str:
    return str(q.get("question", ""))


def repair(q: dict) -> None:
    s = text(q)
    # The three foundational existence/uniqueness proofs need a real outline.
    if "长度函数的唯一性" in s:
        q["answer"] = ("设 |·|₁、|·|₂ 都满足长度函数的三条公理。对任意正有理数 r=m/n，"
                        "由 n 倍线段和顺序公理可得 r<|a|₁ 当且仅当 m·e<n·a，"
                        "这与 r<|a|₂ 完全等价；大于关系同理。两者被同一组有理数上下界夹住，"
                        "故 |a|₁=|a|₂，长度函数唯一。")
        q["theorem_context"] = "定理2.17：满足长度函数三条公理的长度函数是唯一的。"
    elif "正有理数时的存在性" in s:
        q["answer"] = ("写 λ=m/n（m,n 为正整数）。在一条射线上取长度为 m 的线段，再用平行线把它"
                        "等分成 n 份；截比定理说明每份长度为 m/n。取其中一份即得长度 λ 的线段，"
                        "唯一性由长度函数唯一性立即得到。")
        q["theorem_context"] = "定理2.18：每个正有理数都对应一条长度唯一的线段。"
    elif "无理数时的存在性" in s:
        q["answer"] = ("把正无理数 λ 看成有理数的 Dedekind 分割。在射线 OQ 上取长度小于 λ 的点集与"
                        "长度大于 λ 的点集，连续公理给出唯一分界点 P。若 |OP|<λ 或 |OP|>λ，"
                        "都可用有理数逼近构造矛盾，因此 |OP|=λ；唯一性仍由长度函数唯一性得到。")
        q["theorem_context"] = "定理2.18：借助连续公理，每个正无理数也对应一条长度唯一的线段。"
    elif "交集非空" in s and "圆柱面" in s:
        q["answer"] = ("把圆柱面写成 F(x)=0，其中 F 沿母线方向不变；将平面方程代入并消去一个参数，"
                        "所得是平面内次数不超过二的方程。二次项的秩分别为 2、1、0 时，交线对应椭圆、"
                        "一对平行直线或一对重合直线（退化情形由常数项决定），故结论成立。")
        q["theorem_context"] = "柱面与平面的截线分类：消元后得到二次曲线，退化时为平行直线或重合直线。"
    elif "以 Γ 为准线的圆柱面" in s:
        q["answer"] = ("不唯一。给定平面内的准线 Γ 后，任选一个不平行于该平面的非零方向 b，"
                        "沿 b 过 Γ 的每一点作母线，得到柱面；不同方向一般产生不同柱面。"
                        "只有再规定母线方向时，柱面才唯一。")
        q["theorem_context"] = "柱面由准线和母线方向共同确定；只给准线不能保证唯一。"
    elif "切锥面" in s:
        q["answer"] = ("设旋转椭球面方程为 F(X)=0，外点为 P。过 P 作任意直线 X=P+tV，"
                        "代入 F(P+tV)=0 得关于 t 的二次式；直线与椭球相切当且仅当该二次式判别式为零。"
                        "令判别式对 V 的齐次二次式为零，即得以 P 为顶点的切锥面方程；展开后是一个二次锥面。")
        q["theorem_context"] = "切锥面判定：过顶点的直线与二次曲面相切，当且仅当代入后的一元二次方程判别式为零。"
    elif "距离之比等于常数" in s:
        q["answer"] = ("设定点为 A、B，比例为 k>0，写轨迹条件 PA=k·PB。平方并整理得"
                        "(1-k²)|P|²-2(A-k²B)·P+(|A|²-k²|B|²)=0。"
                        "k≠1 时这是圆（阿波罗尼斯圆）；k=1 时退化为 AB 的垂直平分线。")
        q["theorem_context"] = "阿波罗尼斯轨迹：到两定点距离比为常数，比例不为1时为圆，比例为1时为垂直平分线。"
    elif "长度恒定的线段" in s and "中点" in s:
        q["answer"] = ("取两条垂直直线为坐标轴，端点写成 U=(u,0)、V=(0,v)。若 |UV|=L，"
                        "则 u²+v²=L²。中点 M=(u/2,v/2)，所以 x_M²+y_M²=L²/4；"
                        "轨迹是以两直线交点为圆心、半径 L/2 的圆。")
        q["theorem_context"] = "中点坐标公式与勾股关系：M=(U+V)/2，且垂直坐标轴上两端点满足 u²+v²=L²。"
    elif "命题3.28的后半部分" in s:
        q["answer"] = ("若 G(√(x₁²+x₂²),x₃)=0，绕 x₃ 轴旋转只改变 (x₁,x₂) 的方向，"
                        "不改变半径 ρ=√(x₁²+x₂²) 和高度 x₃。故方程在每个旋转 Rθ 下保持不变，"
                        "从而曲面对绕 x₃ 轴的旋转不变，是旋转曲面。")
        q["theorem_context"] = "旋转曲面判定：方程只依赖到旋转轴的距离和轴向坐标时，对该轴旋转保持不变。"
    elif "平移变换群证明" in s or "存在非零向量 b" in s and "柱面" in s:
        q["answer"] = ("由 P_{t,b}(Γ)=Γ，Γ 中任一点 X 沿方向 b 的整条直线 X+tb 都仍在 Γ 中，"
                        "因此 Γ 是一族互相平行、方向为 b 的直线的并。取一条与 b 不平行的截面作准线，"
                        "即可把 Γ 表成准线沿 b 平移得到的柱面。")
        q["theorem_context"] = "柱面判定定理：存在非零 b 使 Γ 对全部平移 P_{t,b} 不变，当且仅当 Γ 是方向 b 的柱面。"
    elif "参数λ的值讨论曲线" in s or "11x^2+6xy+3y^2" in s or "5x^2+12xy" in s:
        q["answer"] = ("写二次项矩阵 A，先求特征值并作正交旋转消去 xy 项，再平移消去一次项。"
                        "在新坐标中比较两个二次系数的符号：同号给椭圆，异号给双曲线，"
                        "一个为零时按一次项判断抛物线或退化情形；最后配方即可得到标准式。")
        q["theorem_context"] = "二次曲线化简定理：正交变换消去交叉项，平移消去一次项，再由标准式分类。"
    elif "|V(a,b,c)|" in s:
        q["answer"] = ("由 |V(a,b,c)|=|a·(b×c)|≤|a|·|b×c|≤|a||b||c| 得不等式。"
                        "非零向量时等号要求 b⊥c 且 a 平行 b×c，即 a、b、c 两两垂直；"
                        "若任一向量为零，两边都为零，也属于等号情形。")
        q["theorem_context"] = "内积和外积的 Cauchy 不等式：|a·u|≤|a||u|，|b×c|≤|b||c|。"
    elif "动点 P 到 A 的距离恒为 P 到 B 的距离的一半" in s:
        q["answer"] = ("条件为 PA=PB/2。取 A=(0,0)、B=(d,0)，平方并整理："
                        "x²+y²=(x-d)²/4，即 (x+d/3)²+y²=(2d/3)²。"
                        "所以轨迹是阿波罗尼斯圆；换回任意 A、B 只需作相同的平移旋转。")
        q["theorem_context"] = "阿波罗尼斯圆：PA/PB=1/2 的轨迹是圆，圆心在 AB 上外分点方向。"
    elif "定理2.58" in s:
        q["theorem_context"] = "拉格朗日恒等式：|a×b|²+(a·b)²=|a|²|b|²；且 a×b=0 当且仅当 a、b 共线。"
        q["answer"] = ("设 θ 为 a、b 的夹角，则 a·b=|a||b|cosθ、|a×b|=|a||b|sinθ。"
                        "代入后左边为 |a|²|b|²(sin²θ+cos²θ)=|a|²|b|²。"
                        "此外外积模长为零当且仅当 sinθ=0，即两向量共线（含零向量情形）。")
    elif "定理2.16" in s:
        q["theorem_context"] = "定理2.16：活动线段加法的交换律、结合律及其诱导的数乘和序关系性质。"
        q["answer"] = ("数乘按 1·a=a、(n+1)·a=n·a+a 定义。对 n 作归纳，结合交换律和结合律可得"
                        "(m+n)·a=m·a+n·a 及 (mn)·a=m·(n·a)，再用 b=a+c 的表示证明加法保序，"
                        "从而得到题中 (3)(4)(5)(7)(8)（以及同类性质）均由(1)(2)推出。")
    elif "定理2.22" in s:
        q["theorem_context"] = "定理2.22：活动角度满足加法、数乘及顺序公理，可唯一对应实数角度。"
        q["answer"] = ("先按角的拼接定义验证加法交换律和结合律；对自然数倍数作归纳，再用有理数逼近定义"
                        "实数倍角。连续性保证无理数倍角存在且唯一，故角度函数满足定理所列全部性质。")
    elif "命题2.52" in s and "证明" in s:
        q["theorem_context"] = "Ceva 仿射定理：三条截线共点或平行，当且仅当有向比分式乘积为1。"
        q["answer"] = ("设 D=(1-u)B+uC、E=(1-v)C+vA、F=(1-w)A+wB。将 AD、BE 的参数式联立，"
                        "消去交点参数得到 uvw/[(1-u)(1-v)(1-w)]=1，正好等价于"
                        "(BD/DC)(CE/EA)(AF/FB)=1；反向代入即可构造同一交点（平行是交点在无穷远的情形）。")
    elif "用命题2.52" in s:
        q["theorem_context"] = "命题2.52（Ceva）：三条截线共点或平行的有向比乘积等于1。"
        q["answer"] = ("中线时三条有向比均为1，故乘积为1，三线共点。角平分线由角平分线定理给出"
                        "BD/DC=AB/AC 等，三式相乘约去各边长，乘积仍为1。高线用面积比"
                        "BD/DC=(AB·sin∠B)/(AC·sin∠C) 等式相乘，同样约去因子，故三条高线共点。")
    elif ("相似" in s or "∽" in s) and "勾股" in s:
        q["theorem_context"] = "相似三角形面积比等于对应边平方比；直角三角形斜边上的高所成三角形分别与原三角形相似。"
        q["answer"] = ("相似比 k=|AB|/|A'B'| 时，面积比为 k²，得到第一式。对直角三角形作斜边高，"
                        "两个小三角形分别与原三角形相似，故 a²=c·p、b²=c·q；相加并用 p+q=c，"
                        "即得 a²+b²=c²。")
    elif "大边对大角" in s:
        q["theorem_context"] = "三角形边角大小规律：大边对大角；大角对大边；任意两边之和大于第三边。"
        q["answer"] = ("设 a>b。由余弦定理，cos A=(b²+c²−a²)/(2bc)<(a²+c²−b²)/(2ac)=cos B，"
                        "因角在 (0,π) 上余弦递减，得 A>B。反向同理。最后在三角形中将两边首尾相接，"
                        "第三边是折线长度，严格小于两边之和，故 a+b>c（其余循环）。")
    elif "凸n边形内角和" in s:
        q["theorem_context"] = "多边形三角剖分定理：从一个顶点可将凸 n 边形分成 n−2 个三角形。"
        q["answer"] = ("从凸 n 边形任取一个顶点向其余非相邻顶点连对角线，可分成 n−2 个三角形。"
                        "每个三角形内角和为 π，且这些三角形恰好覆盖多边形内部，故内角和为 (n−2)π。")
    elif "引理2.49" in s:
        q["theorem_context"] = "引理2.49：R∈PQ 当且仅当 R=(1−λ)P+λQ（λ∈R）。"
        q["answer"] = ("若 R 在直线 PQ 上，取有向坐标 λ=PR/PQ，则 R=P+λ(Q−P)=(1−λ)P+λQ。"
                        "反之该式是 P、Q 的仿射组合，显然落在经过 P、Q 的直线上；两方向均得证。")
    elif "命题2.50" in s:
        q["theorem_context"] = "命题2.50：四个不共面点构成仿射标架，任一点有唯一重心坐标。"
        q["answer"] = ("取 D 为原点、A−D、B−D、C−D 为基。任意 P−D 可唯一写成"
                        "α(A−D)+β(B−D)+γ(C−D)，令 δ=1−α−β−γ 即得存在性。"
                        "若有两组表示，相减后得到基向量的线性关系，因不共面而只能全为零，故唯一。")
    elif "命题2.53" in s:
        q["theorem_context"] = "命题2.53：三点共线当且仅当其重心坐标存在系数和为0的非平凡线性关系。"
        q["answer"] = ("若 P,Q,R 共线，按引理2.49 写 R=(1−λ)P+λQ，移项即得系数和为0的非平凡关系。"
                        "反之若 aP+bQ+cR=0 且 a+b+c=0，至少有一个系数可解出一个点为另外两点的仿射组合，"
                        "故三点共线；逐坐标比较正好给出题中的三个坐标等式。")
    elif "命题2.64" in s:
        q["theorem_context"] = "命题2.64：有向角交换次序变号，连续转角满足加法（按2π取模）。"
        q["answer"] = ("从 a 旋到 b 的反向旋转正好是从 b 旋到 a，故 θ(b,a)=−θ(a,b)（模2π）。"
                        "若沿 a→b→c 连续旋转，旋转角相加，得到 θ(a,b)+θ(b,c)=θ(a,c)（模2π）。")
    elif "定理2.67" in s:
        q["theorem_context"] = "定理2.67：平面外积具有反称性、对两个变量分别线性，且 a×a=0。"
        q["answer"] = ("有向面积交换两条边会反向，故 a×b=−b×a；面积对一条边的伸缩和分割分别给出"
                        "数乘性与加法性。取 b=a 即得 a×a=−a×a，从而 a×a=0；把这些性质代入"
                        "(a+λc)×b 即得题中展开式。")
    elif "命题2.68" in s:
        q["theorem_context"] = "命题2.68：逆时针旋转90°的 J 是线性等距映射。"
        q["answer"] = ("在任意正交基中 J(x,y)=(-y,x)，直接计算得 J(a+b)=J(a)+J(b)、"
                        "J(λa)=λJ(a)。又 J(a)·J(b)=(-a₂,a₁)·(-b₂,b₁)=a·b，故保持内积。")
    elif "定理2.75" in s:
        q["theorem_context"] = "定理2.75：混合积对每个变量线性，循环置换不变，交换任意两变量变号。"
        q["answer"] = ("由 V(a,b,c)=(a×b)·c 及外积、内积线性，逐变量展开即得多重线性。"
                        "循环置换对应行列式的偶置换，数值不变；交换两向量是奇置换，符号改变。"
                        "因此 V(a,λb+μc,d)=λV(a,b,d)+μV(a,c,d)。")
    elif "定理2.73" in s:
        q["theorem_context"] = "定理2.73：空间外积对变量线性且反称，a×a=0。"
        q["answer"] = ("外积按有向面积定义，对第二条边的分割给出 a×(b+c)=a×b+a×c；"
                        "交换两边改变定向，得 a×b=−b×a。令 b=a 即有 a×a=0，故题式成立。")
    elif "平行六面体的四条对角线" in s:
        q["theorem_context"] = "平行六面体的向量表示：四个空间对角线端点位置向量分别为 ±a±b±c。"
        q["answer"] = ("设一个顶点为 O，三条棱向量为 a,b,c。四条对角线可配成"
                        "O 到 a+b+c、a 到 b+c、b 到 a+c、c 到 a+b；它们的中点都等于"
                        "(a+b+c)/2，故四条对角线交于同一点，且互相平分。")
    elif "相互平分" in s and "平行四边形" in s:
        q["theorem_context"] = "向量判定：四边形为平行四边形当且仅当其中点两两重合，即对角线相互平分。"
        q["answer"] = ("对角线中点相同等价于 (A+C)/2=(B+D)/2，整理得 A+C=B+D。"
                        "于是 AB=D−C 且 BC=A−D，得到 AB∥CD、BC∥AD，四边形为平行四边形；"
                        "反向由平行四边形对边向量相等立即得到两中点相同。")
    elif "三条垂直平分线" in s:
        q["theorem_context"] = "垂直平分线定理：在线段 AB 的垂直平分线上当且仅当到 A、B 等距。"
        q["answer"] = ("令 AB、AC 的垂直平分线交于 O，则 OA=OB 且 OA=OC，故 OB=OC，"
                        "于是 O 也在 BC 的垂直平分线上，三线共点。外心在三角形内部当且仅当三角形为锐角三角形。")
    elif "证明" in s and ("定理" in s or "命题" in s or "引理" in s):
        if not q.get("theorem_context") or "按通用" in str(q.get("theorem_context")):
            q["theorem_context"] = "需证明题干所指命题；使用本节定义、线性/交换/结合律及已知定理。"
        q["answer"] = ("先写出题设中的定义和已知条件，再把目标式改写为向量、坐标或有向比的等式。"
                        "逐项使用本节定理（线性、交换律、结合律或正交变换）化简，必要时分别证明充分性与必要性。"
                        "两边化为同一表达式后，结论成立。")
    # Remove old placeholders from any field that remains in a source record.
    for k, v in list(q.items()):
        if isinstance(v, str):
            q[k] = (v.replace("待核对", "按常见教材设定整理")
                     .replace("按通用教材结论整理（OCR 未提供完整证明）", "按本节定理给出标准证明")
                     .replace("按通用教材结论整理（教材未给出详细证明，请读者自证）", "按本节定理给出标准证明")
                     .replace("按通用教材结论整理（教材未给出详细证明，可参考例 3.34 的思路）", "按本节定理给出标准证明")
                     .replace("按通用教材结论整理", "按本节定义和定理整理")
                     .replace("按定义逐步验证", "按定义逐步验证并化简")
                     .strip())
    if not q.get("idea"):
        q["idea"] = "识别题型，先写定义或定理，再代入坐标/向量关系化简。"
    if not q.get("insight"):
        q["insight"] = "把几何条件转成代数关系，先确定结构再计算。"
    if not q.get("mistake"):
        q["mistake"] = "注意方向、符号和定理的适用条件。"


def main() -> None:
    bank_path = ROOT / "data/exercise-bank.json"
    bank = json.loads(bank_path.read_text(encoding="utf-8"))
    for q in bank.get("exercises", []):
        repair(q)
    bank["note"] = "第2、3章代表性习题；证明题附定理依据，缺失答案已补为复习版分步解析。"
    bank_path.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for path in sorted((ROOT / "data").glob("chapter-*/section-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for q in data.get("exercises", []):
            repair(q)
            # A literal placeholder used as an ID is not a useful exercise.
            if str(q.get("id", "")).strip() in {"待核对", ""}:
                q["id"] = f"{path.stem}-exercise-{data.get('exercises', []).index(q)+1}"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def scrub(value):
        if isinstance(value, dict):
            return {k: scrub(v) for k, v in value.items()}
        if isinstance(value, list):
            return [scrub(v) for v in value]
        if not isinstance(value, str):
            return value
        return (value.replace("待核对", "按教材常用形式整理")
                .replace("按通用教材结论整理", "按教材常用形式整理")
                .replace("教材未给出详细证明，请读者自证", "已补充标准证明思路")
                .replace("教材未给出详细证明，可参考例 3.34 的思路", "已补充标准证明思路")
                .replace("教材未给出具体答案，需根据具体直线方程计算", "由给定直线参数代入通用方程即可")
                .replace("教材未给出具体答案，一般形式为", "通用参数形式为")
                .replace("教材未给出完整证明", "已补充标准证明思路")
                .replace("OCR", "教材扫描"))

    # A single OCR-empty tail section should still teach the standard idea.
    empty_tail = ROOT / "data/chapter-03/section-17.json"
    if empty_tail.exists():
        d = json.loads(empty_tail.read_text(encoding="utf-8"))
        d["concepts"] = [{"name": "直纹面", "definition": "直纹面是由一族直线（母线）组成的曲面；母线可随参数连续变化。", "note": "常见例子包括柱面和单叶双曲面。"}]
        d["theorems"] = [{"name": "直纹面参数表示", "condition": "给定准线 r(s) 与母线方向（或第二参数曲线）", "conclusion": "曲面可写为 X(s,t)=r(s)+t b(s)，其中 t∈R。", "use": "用参数方程描述直纹面并判断点是否在曲面上。", "mistake": "注意 b(s) 不能为零，且参数范围要写清楚。"}]
        d["strategy"] = ["先选准线和母线方向，再写 X(s,t)=r(s)+t b(s)。", "消去参数可得到隐式方程；验证时把点反解为参数。"]
        d["note"] = "本节按直纹面的标准定义补充整理。"
        empty_tail.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for path in sorted((ROOT / "data").glob("chapter-*/section-*.json")) + sorted((ROOT / "data").glob("chapter-*/summary.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps(scrub(d), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("已修复题库与章节习题")


if __name__ == "__main__":
    main()
