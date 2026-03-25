# 医院综合自助终端语音工效学适老化系统

## 项目结构

```
6.3/
├── 6.3.1 语音自适应实时处理算法引擎.md  # 论文6.3.1节内容
├── 6.3.2 基于感知习惯的语音交互策略管理系统.md  # 论文6.3.2节内容
├── 6.3.3 适老化集成 SDK 与硬件部署物理规范.md  # 论文6.3.3节内容
├── voice_adaptive_engine.py  # 语音自适应实时处理算法引擎代码实现
├── voice_interaction_strategy.py  # 基于感知习惯的语音交互策略引擎代码实现
├── aging_friendly_sdk.py  # 适老化集成 SDK 代码实现
└── README.md  # 项目说明文档
```

## 项目说明

本项目实现了医院综合自助终端语音工效学适老化系统，包括以下核心组件：

### 1. 语音自适应实时处理算法引擎

**功能特点：**
- 具备"感知-计算-输出"闭环功能
- 支持A/B/C/D四类噪声的实时识别
- 根据噪声类型与强度自动调整参数
- 实现适老化模式的智能切换
- 提供安全边界与约束机制

**核心模块：**
- `NoiseClassifier`：噪声类型分类器
- `ParameterMapper`：参数映射器
- `DynamicAdjuster`：动态调节器
- `SafetyConstraints`：安全约束管理
- `VoiceAdaptiveEngine`：核心引擎类

**使用方法：**

```python
from voice_adaptive_engine import VoiceAdaptiveEngine

# 初始化引擎
engine = VoiceAdaptiveEngine()

# 启用适老化模式
engine.set_aging_mode(True)

# 处理音频数据
audio_data = ...  # 音频数据数组
result = engine.process_audio(audio_data)

# 获取处理结果
print(f"噪声类型: {result['noise_type']}")
print(f"当前SNR: {result['snr']:.2f} dB")
print(f"目标SNR: {result['parameters']['target_snr']:.2f} dB")
print(f"语速: {result['parameters']['speech_rate']:.1f} 字/秒")
print(f"EQ策略: {result['parameters']['eq_strategy']}")
print(f"提示音: {result['parameters']['alert_tone']}")
print(f"重复机制: {'启用' if result['parameters']['repeat_mechanism'] else '禁用'}")
print(f"调整增益: {result['gain']:.2f} dB")
print(f"输出声压级: {result['spl']:.2f} dB SPL")
```

**运行示例：**

```bash
python voice_adaptive_engine.py
```

### 2. 基于"感知习惯"的语音交互策略管理系统

**功能特点：**
- 注意力引导机制，减少首词丢失现象
- 短句串列模式，优化信息传递效率
- 多模态交互，增强信息感知
- 用户反馈与学习机制，持续优化交互策略

**核心模块：**
- 注意力引导模块
- 话术管理模块
- 多模态交互模块
- 用户反馈与学习模块

### 3. 适老化集成 SDK 与硬件部署物理规范

**功能特点：**
- 标准化的SDK接口，易于集成
- 统一的硬件部署规范
- 性能与兼容性要求
- 安全与合规保障

**核心模块：**
- `HardwareAbstractionLayer`：硬件抽象层
- `ConfigurationManager`：配置管理模块
- `MonitoringAndAnalysisModule`：监控与分析模块
- `AgingFriendlySDK`：核心SDK类

**使用方法：**

```python
from aging_friendly_sdk import AgingFriendlySDK

# 初始化 SDK
sdk = AgingFriendlySDK()
sdk.initialize()

# 启用适老化模式
sdk.set_aging_mode(True)

# 处理音频数据
audio_data = ...  # 音频数据数组
result = sdk.process_audio(audio_data)

# 获取交互策略
strategy = sdk.get_interaction_strategy("registration", "user123")

# 处理用户反馈
sdk.process_user_feedback("good")

# 获取系统状态
status = sdk.get_status()

# 导出指标数据
sdk.export_metrics("metrics.json")

# 关闭 SDK
sdk.shutdown()
```

**运行示例：**

```bash
python aging_friendly_sdk.py
```

**核心内容：**
- SDK架构与设计理念
- 核心功能模块
- 硬件部署物理规范
- 集成与部署流程

## 技术要求

- Python 3.6+
- NumPy 1.18+

## 运行环境

1. 安装依赖：
   ```bash
   pip install numpy
   ```

2. 运行示例：
   ```bash
   python voice_adaptive_engine.py
   ```

## 项目意义

本项目为医院自助终端的语音适老化提供了完整的解决方案，通过：

1. **技术创新**：实现了基于噪声环境的自适应语音处理
2. **用户体验优化**：针对老年用户的感知习惯设计交互策略
3. **标准化部署**：提供了SDK与硬件规范，便于厂商集成
4. **工程落地**：从理论研究到实际代码实现，确保方案可执行性

该系统有望显著提升老年用户在医院自助终端的使用体验，降低操作难度，提高服务效率。