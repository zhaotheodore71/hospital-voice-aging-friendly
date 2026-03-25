#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
适老化集成 SDK

本模块实现了医院综合自助终端语音适老化集成 SDK，
整合了语音自适应处理算法引擎和基于感知习惯的语音交互策略引擎，
提供标准化的接口和工具，便于厂商快速集成和部署。
"""

import os
import json
import time
import threading
import logging
from datetime import datetime

# 导入核心引擎
from voice_adaptive_engine import VoiceAdaptiveEngine
from voice_interaction_strategy import VoiceInteractionStrategyEngine

class HardwareAbstractionLayer:
    """硬件抽象层
    
    提供统一的硬件设备接口，屏蔽底层硬件差异
    """
    
    def __init__(self):
        """初始化硬件抽象层"""
        self.audio_devices = {}
        self.microphone_devices = {}
        self.speaker_devices = {}
        self.is_initialized = False
    
    def initialize(self):
        """初始化硬件设备
        
        Returns:
            bool: 初始化是否成功
        """
        try:
            # 模拟硬件设备检测
            self._detect_audio_devices()
            self._detect_microphone_devices()
            self._detect_speaker_devices()
            self.is_initialized = True
            return True
        except Exception as e:
            logging.error(f"硬件初始化失败: {e}")
            return False
    
    def _detect_audio_devices(self):
        """检测音频设备"""
        # 模拟检测结果
        self.audio_devices = {
            "default": "系统默认音频设备",
            "usb_audio": "USB音频设备",
            "hdmi_audio": "HDMI音频设备"
        }
    
    def _detect_microphone_devices(self):
        """检测麦克风设备"""
        # 模拟检测结果
        self.microphone_devices = {
            "default": "系统默认麦克风",
            "array_mic": "麦克风阵列",
            "external_mic": "外部麦克风"
        }
    
    def _detect_speaker_devices(self):
        """检测扬声器设备"""
        # 模拟检测结果
        self.speaker_devices = {
            "default": "系统默认扬声器",
            "built_in": "内置扬声器",
            "external_speaker": "外部扬声器"
        }
    
    def get_audio_devices(self):
        """获取音频设备列表
        
        Returns:
            dict: 音频设备列表
        """
        return self.audio_devices
    
    def get_microphone_devices(self):
        """获取麦克风设备列表
        
        Returns:
            dict: 麦克风设备列表
        """
        return self.microphone_devices
    
    def get_speaker_devices(self):
        """获取扬声器设备列表
        
        Returns:
            dict: 扬声器设备列表
        """
        return self.speaker_devices
    
    def set_active_microphone(self, mic_id):
        """设置活动麦克风
        
        Args:
            mic_id: 麦克风ID
            
        Returns:
            bool: 设置是否成功
        """
        if mic_id in self.microphone_devices:
            logging.info(f"设置活动麦克风: {mic_id}")
            return True
        else:
            logging.error(f"麦克风设备不存在: {mic_id}")
            return False
    
    def set_active_speaker(self, speaker_id):
        """设置活动扬声器
        
        Args:
            speaker_id: 扬声器ID
            
        Returns:
            bool: 设置是否成功
        """
        if speaker_id in self.speaker_devices:
            logging.info(f"设置活动扬声器: {speaker_id}")
            return True
        else:
            logging.error(f"扬声器设备不存在: {speaker_id}")
            return False
    
    def capture_audio(self, duration=1.0):
        """捕获音频数据
        
        Args:
            duration: 捕获时长（秒）
            
        Returns:
            list: 音频数据
        """
        # 模拟音频捕获
        import numpy as np
        sample_rate = 44100
        samples = int(sample_rate * duration)
        audio_data = np.random.normal(0, 0.05, samples).tolist()
        return audio_data
    
    def play_audio(self, audio_data, sample_rate=44100):
        """播放音频数据
        
        Args:
            audio_data: 音频数据
            sample_rate: 采样率
            
        Returns:
            bool: 播放是否成功
        """
        # 模拟音频播放
        logging.info(f"播放音频，长度: {len(audio_data)} 采样点")
        return True

class ConfigurationManager:
    """配置管理模块
    
    支持参数配置与运行时调整
    """
    
    def __init__(self, config_path=None):
        """初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path or os.path.join(os.path.dirname(__file__), "config.json")
        self.default_config = self._get_default_config()
        self.config = self._load_config()
    
    def _get_default_config(self):
        """获取默认配置"""
        return {
            "adaptive_engine": {
                "default_snr": 6.0,
                "min_snr": 4.0,
                "max_spl": 85.0,
                "default_speech_rate": 2.8,
                "min_speech_rate": 2.2,
                "max_speech_rate": 3.4
            },
            "interaction_strategy": {
                "alert_tone_duration": 0.3,
                "silence_duration_base": 0.4,
                "first_word_volume_boost": 1.02,
                "first_word_duration_boost": 1.15
            },
            "hardware": {
                "preferred_microphone": "default",
                "preferred_speaker": "default",
                "sample_rate": 44100,
                "buffer_size": 1024
            },
            "safety": {
                "max_spl": 85.0,
                "min_spl": 40.0,
                "max_gain": 20.0,
                "min_gain": 0.0
            },
            "logging": {
                "level": "INFO",
                "file": "sdk.log"
            }
        }
    
    def _load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # 合并默认配置
                return self._merge_configs(self.default_config, config)
            else:
                return self.default_config
        except Exception as e:
            logging.error(f"加载配置文件失败: {e}")
            return self.default_config
    
    def _merge_configs(self, default, custom):
        """合并配置
        
        Args:
            default: 默认配置
            custom: 自定义配置
            
        Returns:
            dict: 合并后的配置
        """
        for key, value in custom.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                default[key] = self._merge_configs(default[key], value)
            else:
                default[key] = value
        return default
    
    def save_config(self):
        """保存配置到文件
        
        Returns:
            bool: 保存是否成功
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logging.error(f"保存配置文件失败: {e}")
            return False
    
    def get(self, key, default=None):
        """获取配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key, value):
        """设置配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            value: 配置值
            
        Returns:
            bool: 设置是否成功
        """
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        return True
    
    def get_adaptive_engine_config(self):
        """获取自适应引擎配置
        
        Returns:
            dict: 自适应引擎配置
        """
        return self.get("adaptive_engine", {})
    
    def get_interaction_strategy_config(self):
        """获取交互策略配置
        
        Returns:
            dict: 交互策略配置
        """
        return self.get("interaction_strategy", {})
    
    def get_hardware_config(self):
        """获取硬件配置
        
        Returns:
            dict: 硬件配置
        """
        return self.get("hardware", {})
    
    def get_safety_config(self):
        """获取安全配置
        
        Returns:
            dict: 安全配置
        """
        return self.get("safety", {})

class MonitoringAndAnalysisModule:
    """监控与分析模块
    
    实现系统状态监控与数据采集
    """
    
    def __init__(self):
        """初始化监控与分析模块"""
        self.metrics = {
            "noise_level": [],
            "snr": [],
            "speech_rate": [],
            "gain": [],
            "spl": [],
            "user_interactions": [],
            "errors": []
        }
        self.start_time = datetime.now()
        self.lock = threading.Lock()
    
    def record_metric(self, metric_name, value, timestamp=None):
        """记录指标
        
        Args:
            metric_name: 指标名称
            value: 指标值
            timestamp: 时间戳
        """
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        
        timestamp = timestamp or datetime.now().isoformat()
        with self.lock:
            self.metrics[metric_name].append({
                "timestamp": timestamp,
                "value": value
            })
        
        # 限制历史数据长度
        max_records = 1000
        if len(self.metrics[metric_name]) > max_records:
            self.metrics[metric_name] = self.metrics[metric_name][-max_records:]
    
    def record_user_interaction(self, interaction_type, duration, success):
        """记录用户交互
        
        Args:
            interaction_type: 交互类型
            duration: 交互时长（秒）
            success: 是否成功
        """
        self.record_metric("user_interactions", {
            "type": interaction_type,
            "duration": duration,
            "success": success
        })
    
    def record_error(self, error_type, message):
        """记录错误
        
        Args:
            error_type: 错误类型
            message: 错误信息
        """
        self.record_metric("errors", {
            "type": error_type,
            "message": message
        })
    
    def get_metrics(self, metric_name=None, start_time=None, end_time=None):
        """获取指标数据
        
        Args:
            metric_name: 指标名称，None表示所有指标
            start_time: 开始时间
            end_time: 结束时间
            
        Returns:
            dict: 指标数据
        """
        if metric_name:
            metrics = {metric_name: self.metrics.get(metric_name, [])}
        else:
            metrics = self.metrics.copy()
        
        # 时间过滤
        if start_time or end_time:
            for name, data in metrics.items():
                filtered_data = []
                for item in data:
                    item_time = datetime.fromisoformat(item["timestamp"])
                    if start_time and item_time < start_time:
                        continue
                    if end_time and item_time > end_time:
                        continue
                    filtered_data.append(item)
                metrics[name] = filtered_data
        
        return metrics
    
    def get_statistics(self):
        """获取统计信息
        
        Returns:
            dict: 统计信息
        """
        stats = {}
        
        for metric_name, data in self.metrics.items():
            if not data:
                continue
            
            if metric_name == "user_interactions":
                success_count = sum(1 for item in data if item["value"]["success"])
                total_count = len(data)
                stats["interaction_success_rate"] = success_count / total_count if total_count > 0 else 0
                stats["average_interaction_duration"] = sum(item["value"]["duration"] for item in data) / total_count if total_count > 0 else 0
            elif metric_name == "errors":
                stats["error_count"] = len(data)
            elif metric_name in ["noise_level", "snr", "speech_rate", "gain", "spl"]:
                values = [item["value"] for item in data]
                if values:
                    stats[f"{metric_name}_average"] = sum(values) / len(values)
                    stats[f"{metric_name}_min"] = min(values)
                    stats[f"{metric_name}_max"] = max(values)
        
        stats["uptime"] = (datetime.now() - self.start_time).total_seconds()
        
        return stats
    
    def export_metrics(self, filename):
        """导出指标数据
        
        Args:
            filename: 导出文件名
            
        Returns:
            bool: 导出是否成功
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "metrics": self.metrics,
                    "statistics": self.get_statistics(),
                    "export_time": datetime.now().isoformat()
                }, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logging.error(f"导出指标数据失败: {e}")
            return False

class AgingFriendlySDK:
    """适老化集成 SDK
    
    整合语音自适应处理算法引擎和基于感知习惯的语音交互策略引擎，
    提供标准化的接口和工具，便于厂商快速集成和部署。
    """
    
    def __init__(self, config_path=None):
        """初始化 SDK
        
        Args:
            config_path: 配置文件路径
        """
        # 初始化日志
        self._setup_logging()
        
        # 初始化模块
        self.config_manager = ConfigurationManager(config_path)
        self.hardware_abstraction = HardwareAbstractionLayer()
        self.monitoring_module = MonitoringAndAnalysisModule()
        
        # 初始化核心引擎
        self.adaptive_engine = VoiceAdaptiveEngine()
        self.interaction_engine = VoiceInteractionStrategyEngine()
        
        # 系统状态
        self.is_initialized = False
        self.is_running = False
        self.thread = None
    
    def _setup_logging(self):
        """设置日志"""
        log_file = os.path.join(os.path.dirname(__file__), "sdk.log")
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("AgingFriendlySDK")
    
    def initialize(self):
        """初始化 SDK
        
        Returns:
            bool: 初始化是否成功
        """
        self.logger.info("初始化适老化 SDK...")
        
        try:
            # 初始化硬件
            if not self.hardware_abstraction.initialize():
                self.logger.error("硬件初始化失败")
                return False
            
            # 应用配置
            self._apply_config()
            
            # 启动监控线程
            self.is_running = True
            self.thread = threading.Thread(target=self._monitoring_loop, daemon=True)
            self.thread.start()
            
            self.is_initialized = True
            self.logger.info("适老化 SDK 初始化成功")
            return True
        except Exception as e:
            self.logger.error(f"初始化失败: {e}")
            return False
    
    def _apply_config(self):
        """应用配置"""
        # 应用自适应引擎配置
        adaptive_config = self.config_manager.get_adaptive_engine_config()
        # 这里可以根据配置调整自适应引擎参数
        
        # 应用交互策略配置
        interaction_config = self.config_manager.get_interaction_strategy_config()
        # 这里可以根据配置调整交互策略引擎参数
        
        # 应用硬件配置
        hardware_config = self.config_manager.get_hardware_config()
        preferred_mic = hardware_config.get("preferred_microphone", "default")
        preferred_speaker = hardware_config.get("preferred_speaker", "default")
        
        self.hardware_abstraction.set_active_microphone(preferred_mic)
        self.hardware_abstraction.set_active_speaker(preferred_speaker)
    
    def _monitoring_loop(self):
        """监控循环"""
        while self.is_running:
            try:
                # 采集环境噪声
                audio_data = self.hardware_abstraction.capture_audio(0.5)
                
                # 处理音频数据
                result = self.adaptive_engine.process_audio(audio_data)
                
                # 记录指标
                self.monitoring_module.record_metric("noise_level", result.get("spl", 0) - result.get("snr", 0))
                self.monitoring_module.record_metric("snr", result.get("snr", 0))
                self.monitoring_module.record_metric("speech_rate", result.get("parameters", {}).get("speech_rate", 0))
                self.monitoring_module.record_metric("gain", result.get("gain", 0))
                self.monitoring_module.record_metric("spl", result.get("spl", 0))
                
                # 休眠
                time.sleep(1)
            except Exception as e:
                self.logger.error(f"监控循环错误: {e}")
                time.sleep(1)
    
    def set_aging_mode(self, enabled):
        """设置适老化模式
        
        Args:
            enabled: 是否启用适老化模式
            
        Returns:
            bool: 设置是否成功
        """
        try:
            self.adaptive_engine.set_aging_mode(enabled)
            self.logger.info(f"适老化模式已{'启用' if enabled else '禁用'}")
            return True
        except Exception as e:
            self.logger.error(f"设置适老化模式失败: {e}")
            return False
    
    def process_audio(self, audio_data):
        """处理音频数据
        
        Args:
            audio_data: 音频数据
            
        Returns:
            dict: 处理结果
        """
        try:
            result = self.adaptive_engine.process_audio(audio_data)
            return result
        except Exception as e:
            self.logger.error(f"处理音频数据失败: {e}")
            self.monitoring_module.record_error("audio_processing", str(e))
            return {}
    
    def get_interaction_strategy(self, scene, user_id=None, noise_level=None):
        """获取交互策略
        
        Args:
            scene: 场景
            user_id: 用户ID
            noise_level: 噪声电平
            
        Returns:
            dict: 交互策略
        """
        try:
            self.interaction_engine.set_scene(scene)
            if user_id:
                self.interaction_engine.set_user_id(user_id)
            if noise_level:
                self.interaction_engine.set_noise_level(noise_level)
            
            strategy = self.interaction_engine.get_next_interaction()
            return strategy
        except Exception as e:
            self.logger.error(f"获取交互策略失败: {e}")
            self.monitoring_module.record_error("interaction_strategy", str(e))
            return {}
    
    def process_user_feedback(self, feedback):
        """处理用户反馈
        
        Args:
            feedback: 用户反馈
            
        Returns:
            bool: 处理是否成功
        """
        try:
            self.interaction_engine.process_user_feedback(feedback)
            return True
        except Exception as e:
            self.logger.error(f"处理用户反馈失败: {e}")
            return False
    
    def get_status(self):
        """获取系统状态
        
        Returns:
            dict: 系统状态
        """
        status = {
            "is_initialized": self.is_initialized,
            "is_running": self.is_running,
            "adaptive_engine_status": self.adaptive_engine.get_status(),
            "interaction_engine_status": self.interaction_engine.get_status(),
            "hardware_status": {
                "initialized": self.hardware_abstraction.is_initialized,
                "microphones": self.hardware_abstraction.get_microphone_devices(),
                "speakers": self.hardware_abstraction.get_speaker_devices()
            },
            "statistics": self.monitoring_module.get_statistics()
        }
        return status
    
    def get_metrics(self, metric_name=None, start_time=None, end_time=None):
        """获取指标数据
        
        Args:
            metric_name: 指标名称
            start_time: 开始时间
            end_time: 结束时间
            
        Returns:
            dict: 指标数据
        """
        return self.monitoring_module.get_metrics(metric_name, start_time, end_time)
    
    def export_metrics(self, filename):
        """导出指标数据
        
        Args:
            filename: 导出文件名
            
        Returns:
            bool: 导出是否成功
        """
        return self.monitoring_module.export_metrics(filename)
    
    def save_config(self):
        """保存配置
        
        Returns:
            bool: 保存是否成功
        """
        return self.config_manager.save_config()
    
    def shutdown(self):
        """关闭 SDK
        
        Returns:
            bool: 关闭是否成功
        """
        self.logger.info("关闭适老化 SDK...")
        
        try:
            self.is_running = False
            if self.thread:
                self.thread.join(timeout=5)
            
            self.is_initialized = False
            self.logger.info("适老化 SDK 已关闭")
            return True
        except Exception as e:
            self.logger.error(f"关闭 SDK 失败: {e}")
            return False

if __name__ == "__main__":
    """示例使用"""
    print("适老化集成 SDK 示例")
    print("=" * 60)
    
    # 初始化 SDK
    sdk = AgingFriendlySDK()
    if not sdk.initialize():
        print("SDK 初始化失败")
        exit(1)
    
    # 启用适老化模式
    sdk.set_aging_mode(True)
    print("适老化模式已启用")
    
    # 模拟音频数据
    import numpy as np
    sample_rate = 44100
    duration = 1.0
    audio_data = np.random.normal(0, 0.05, int(sample_rate * duration)).tolist()
    
    # 处理音频
    print("\n处理音频数据...")
    result = sdk.process_audio(audio_data)
    print(f"噪声类型: {result.get('noise_type', '未知')}")
    print(f"当前SNR: {result.get('snr', 0):.2f} dB")
    print(f"目标SNR: {result.get('parameters', {}).get('target_snr', 0):.2f} dB")
    print(f"语速: {result.get('parameters', {}).get('speech_rate', 0):.1f} 字/秒")
    print(f"EQ策略: {result.get('parameters', {}).get('eq_strategy', '未知')}")
    print(f"调整增益: {result.get('gain', 0):.2f} dB")
    print(f"输出声压级: {result.get('spl', 0):.2f} dB SPL")
    
    # 获取交互策略
    print("\n获取交互策略...")
    strategy = sdk.get_interaction_strategy("registration", "user123")
    print(f"话术: {strategy.get('dialogue', '无')}")
    print(f"短句串列: {strategy.get('short_sentences', [])}")
    
    # 处理用户反馈
    print("\n处理用户反馈...")
    sdk.process_user_feedback("good")
    print("用户反馈已处理")
    
    # 获取系统状态
    print("\n获取系统状态...")
    status = sdk.get_status()
    print(f"SDK 初始化状态: {status.get('is_initialized', False)}")
    print(f"SDK 运行状态: {status.get('is_running', False)}")
    print(f"统计信息: {status.get('statistics', {})}")
    
    # 导出指标
    print("\n导出指标数据...")
    export_filename = f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    if sdk.export_metrics(export_filename):
        print(f"指标数据已导出到: {export_filename}")
    else:
        print("指标数据导出失败")
    
    # 关闭 SDK
    print("\n关闭 SDK...")
    sdk.shutdown()
    print("SDK 已关闭")
    
    print("\n" + "=" * 60)
    print("适老化集成 SDK 示例完成！")
