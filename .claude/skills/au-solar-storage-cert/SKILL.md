---
name: au-solar-storage-cert
description: 澳洲光伏逆变器与电池储能系统认证评估专家。适用于研发设计阶段评估产品是否符合澳洲市场准入要求。当用户需要：(1) 查询澳洲必做标准清单（如AS/NZS 4777.2、AS/NZS 5139），(2) 评估热设计与防火要求，(3) 计算爬电距离和电气间隙（IEC 62109），(4) 评估电池外壳机械结构与IP防护，(5) 检查DRM接口和RCMU要求，(6) 了解CEC列名流程时触发此Skill。
---

# 澳洲光伏储能认证评估

研发设计阶段评估光伏逆变器和电池PACK是否符合澳洲市场准入要求。

## 工作流程

1. **识别产品类型** → 输出对应澳洲标准清单
2. **逐项评估** → 热设计、安规距离、机械结构、电气接口
3. **CEC列名准备** → 整理所需文档和测试报告

## 标准识别

根据产品类型快速确定必做标准：

| 产品类型 | 核心标准 |
|---------|---------|
| **并网逆变器** | AS/NZS 4777.2 (Grid Connection), IEC 62109-1/2 (Safety) |
| **混合逆变器** | AS/NZS 4777.2 + AS/NZS 5139 + IEC 62109-1/2 |
| **电池系统/PACK** | AS/NZS 5139 (Installation), IEC 62619 (Safety), UN38.3 (Transport) |
| **锂电池模组** | AS/NZS 5139 + IEC 62133-2 + IEC 62619 |
| **BMS** | IEC 62619, AS/NZS 5139 (integration requirements) |

详细标准条款解读见 [references/standards_detail.md](references/standards_detail.md)

## 热设计评估 (AS/NZS 5139)

防止火灾蔓延的核心要求：

### 温度限制
- **散热器表面**: 建议控制在 ≤85°C (稳态工作)
- **外壳表面**: ≤70°C (可接触表面，防烫伤)
- **电池模组表面**: ≤55°C (最佳工作温度区间)

### 评估要点
```
□ 是否有热仿真报告（CFD分析）？
□ 散热器与电池仓是否物理隔离？
□ 外壳材料是否符合阻燃等级（建议 V-0 或 5VA）？
□ 是否设计有热失控传播抑制措施？
```

## 安规距离计算 (IEC 62109-1)

使用 `scripts/calc_creepage.py` 计算爬电距离和电气间隙。

### 快速参考 (污染等级 PD2)

| 工作电压 DC | 基本绝缘爬电距离 | 加强绝缘爬电距离 | 基本间隙 | 加强间隙 |
|------------|-----------------|-----------------|---------|---------|
| 400V | 2.0mm | 4.0mm | 1.6mm | 3.2mm |
| 600V | 3.0mm | 6.0mm | 2.5mm | 5.0mm |
| 1000V | 5.0mm | 10.0mm | 4.0mm | 8.0mm |
| 1500V | 7.5mm | 15.0mm | 6.0mm | 12.0mm |

**注意**: 实际计算需考虑材料组别（CTI值）和污染等级，请使用脚本精确计算。

## 机械结构评估 (AS/NZS 5139)

### 外壳坚固性
- **冲击测试**: 7J冲击能量（外壳易受损部位）
- **静载荷**: 顶部 ≥ 100kg（如有安装需求）
- **材料厚度**: 金属外壳 ≥0.8mm（不锈钢可减至0.5mm）

### 防爆泄压设计
```
□ 电池仓是否设计泄压阀或防爆膜？
□ 泄压方向是否避开人员活动区域？
□ 单体电池是否有泄压阀？
```

### IP防护等级
- **户内安装**: IP20 最低，推荐 IP21
- **户外安装**: IP54 最低，推荐 IP65
- **电池仓**: 建议 IP44 以上（防液体侵入）

## 电气接口检查

### DRM 接口 (AS/NZS 4777.2)
```
□ 是否配备 DRM0-DRM8 功能（通过 RJ45 接口）？
□ 响应时间是否 ≤2s（DRM0 断开）？
□ 是否支持远程关断指令？
```

| DRM模式 | 要求动作 |
|--------|---------|
| DRM0 | 断开逆变器与电网连接 |
| DRM1 | 功率降至 ≤0% (P≤0) |
| DRM2 | 功率降至 ≤50% |
| DRM5 | 增加有功功率消耗 |

### 残余电流监测 (RCMU)
```
□ 是否内置 RCMU（Type B 或 B+）？
□ 检测阈值：≤300mA（一般要求）
□ 响应时间：符合 IEC 62109-2 要求
```

## CEC 列名要点

### 必备文件清单
1. **测试报告** - 具备NATA资质实验室出具
   - IEC 62109-1/2 安全测试
   - AS/NZS 4777.2 并网测试
   - (如适用) AS/NZS 5139 安装要求符合性

2. **技术文档**
   - 电气原理图
   - PCB布局图（含安规距离标注）
   - BOM清单（含关键元器件认证信息）
   - 用户手册

3. **产品标签** - 符合 AS/NZS 4777.2 标识要求

### 关键时间节点
- 测试周期：6-10周（视产品复杂度）
- CEC审核：2-4周
- 年度维护：需定期更新测试报告

## 可用工具

### 1. 爬电距离计算器
```bash
python scripts/calc_creepage.py --voltage 1000 --cti 3 --pd 2
python scripts/calc_creepage.py -v 1500 -c 2 -p 2 --insulation reinforced
```

### 2. PDF标准解析器（用于查询知识库）
```bash
# 首次使用需安装依赖（任选一个）
pip install pymupdf          # 推荐
pip install pdfplumber       # 备选
pip install pypdf            # 备选

# 列出所有PDF文档
python scripts/pdf_reader.py --list

# 搜索标准中的关键词
python scripts/pdf_reader.py --file "IEC 62619" --search "热失控"
python scripts/pdf_reader.py --search-all "爬电距离"  # 全局搜索

# 读取指定页面
python scripts/pdf_reader.py --file "AS NZS 4777.2" --pages 15-25
```

**当用户询问具体标准条款时**，使用 `pdf_reader.py` 从PDF知识库中提取准确内容。

## 参考资料

### 核心参考文档
- **详细标准条款**: [references/standards_detail.md](references/standards_detail.md)

### PDF标准知识库
完整认证标准文档存放在 `references/pdf_standards/`，索引见 [references/pdf_index.md](references/pdf_index.md)

**核心标准文档**:
| 标准 | 文件路径 | 用途 |
|-----|---------|------|
| AS/NZS 4777.2 | `pdf_standards/AS NZS 4777.2-2020(+A1-2021).pdf` | 并网要求 |
| IEC 62109-1 | `pdf_standards/IEC 62109-1-2010.pdf` | 逆变器安全 |
| IEC 62109-2 | `pdf_standards/IEC 62109-2-2011.pdf` | EMC要求 |
| IEC 62619 | `pdf_standards/IEC 62619-2022（中文版）.pdf` | 电池安全 |
| IEC 62116 | `pdf_standards/IEC 62116-2014.pdf` | 反孤岛测试 |

**查询指南**: 当用户询问具体标准条款时，查阅对应PDF文档获取准确内容。
