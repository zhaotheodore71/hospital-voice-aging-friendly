#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医院综合自助终端语音工效学适老化算法引擎

本模块实现了语音自适应实时处理算法引擎，具备"感知-计算-输出"闭环功能，
能够根据环境噪声与用户特征自动调整语音输出参数，确保老年用户在医院大厅噪声环境下获得清晰、舒适的语音交互体验。
"""

import numpy as np
import time
from collections import deque

class NoiseClassifier:
    """噪声类型分类器
    
    实现A/B/C/D四类噪声的识别
    """
    
    def __init__(self):
        """初始化噪声分类器"""
        # 噪声类型特征阈值
        self.noise_thresholds = {
            'A': {  # 安静平稳背景型
                'lufs_range': (-33, -32),
                'energy_modulation': 0.8,
                'dynamic_range': 0.04,
                'speech_band_ratio': 0.55
            },
            'B': {  # 安静稳态人声学
                'lufs_range': (-34, -33),
                'energy_modulation': (0.35, 0.45),
                'dynamic_range': 0.02
            },
            'C': {  # 嘈杂稳态人声型
                'lufs_range': (-33, -31),
                'energy_modulation': (0.40, 0.45),
                'dynamic_range': (0.02, 0.03)
            },
            'D': {  # 嘈杂复合干扰型
                'lufs_range': (-31, float('inf')),
                'energy_modulation': (0.40, 0.45),
                'dynamic_range': 0.025
            }
        }
    
    def calculate_features(self, audio_data):
        """计算音频特征
        
        Args:
            audio_data: 音频数据数组
            
        Returns:
            dict: 特征字典
        """
        # 计算LUFS (简化实现)
        lufs = self._calculate_lufs(audio_data)
        
        # 计算能量调制
        energy_modulation = self._calculate_energy_modulation(audio_data)
        
        # 计算动态范围
        dynamic_range = self._calculate_dynamic_range(audio_data)
        
        # 计算语音频段比率
        speech_band_ratio = self._calculate_speech_band_ratio(audio_data)
        
        return {
            'lufs': lufs,
            'energy_modulation': energy_modulation,
            'dynamic_range': dynamic_range,
            'speech_band_ratio': speech_band_ratio
        }
    
    def classify(self, features):
        """分类噪声类型
        
        Args:
            features: 特征字典
            
        Returns:
            str: 噪声类型 (A/B/C/D)
        """
        lufs = features['lufs']
        energy_modulation = features['energy_modulation']
        dynamic_range = features['dynamic_range']
        speech_band_ratio = features.get('speech_band_ratio', 0)
        
        # 按优先级分类
        # 首先检查D类噪声
        if lufs >= self.noise_thresholds['D']['lufs_range'][0]:
            if (energy_modulation >= self.noise_thresholds['D']['energy_modulation'][0] and
                energy_modulation <= self.noise_thresholds['D']['energy_modulation'][1] and
                dynamic_range >= self.noise_thresholds['D']['dynamic_range']):
                return 'D'
        
        # 检查C类噪声
        if (lufs >= self.noise_thresholds['C']['lufs_range'][0] and
            lufs <= self.noise_thresholds['C']['lufs_range'][1]):
            if (energy_modulation >= self.noise_thresholds['C']['energy_modulation'][0] and
                energy_modulation <= self.noise_thresholds['C']['energy_modulation'][1] and
                dynamic_range >= self.noise_thresholds['C']['dynamic_range'][0] and
                dynamic_range <= self.noise_thresholds['C']['dynamic_range'][1]):
                return 'C'
        
        # 检查B类噪声
        if (lufs >= self.noise_thresholds['B']['lufs_range'][0] and
            lufs <= self.noise_thresholds['B']['lufs_range'][1]):
            if (energy_modulation >= self.noise_thresholds['B']['energy_modulation'][0] and
                energy_modulation <= self.noise_thresholds['B']['energy_modulation'][1] and
                dynamic_range <= self.noise_thresholds['B']['dynamic_range']):
                return 'B'
        
        # 检查A类噪声
        if (lufs >= self.noise_thresholds['A']['lufs_range'][0] and
            lufs <= self.noise_thresholds['A']['lufs_range'][1]):
            if (energy_modulation >= self.noise_thresholds['A']['energy_modulation'] and
                dynamic_range >= self.noise_thresholds['A']['dynamic_range'] and
                speech_band_ratio <= self.noise_thresholds['A']['speech_band_ratio']):
                return 'A'
        
        # 默认返回C类（医院大厅最常见）
        return 'C'
    
    def _calculate_lufs(self, audio_data):
        """计算LUFS (简化实现)"""
        # 简化实现，实际应使用标准LUFS计算方法
        rms = np.sqrt(np.mean(np.square(audio_data)))
        if rms == 0:
            return -90  # 最小LUFS值
        lufs = 20 * np.log10(rms / 0.00002)
        return max(-90, lufs)
    
    def _calculate_energy_modulation(self, audio_data):
        """计算能量调制"""
        # 分帧计算能量
        frame_size = 1024
        hop_size = 512
        frames = []
        for i in range(0, len(audio_data) - frame_size, hop_size):
            frame = audio_data[i:i+frame_size]
            energy = np.sum(np.square(frame))
            frames.append(energy)
        
        if len(frames) < 2:
            return 0
        
        # 计算能量标准差与均值的比值
        std_energy = np.std(frames)
        mean_energy = np.mean(frames)
        if mean_energy == 0:
            return 0
        
        return std_energy / mean_energy
    
    def _calculate_dynamic_range(self, audio_data):
        """计算动态范围"""
        if len(audio_data) == 0:
            return 0
        
        peak = np.max(np.abs(audio_data))
        rms = np.sqrt(np.mean(np.square(audio_data)))
        if rms == 0:
            return 0
        
        return peak / rms
    
    def _calculate_speech_band_ratio(self, audio_data):
        """计算语音频段比率"""
        # 简化实现，实际应使用FFT分析
        # 假设语音频段为300-3400Hz
        # 这里返回一个模拟值
        return np.random.uniform(0.4, 0.7)

class ParameterMapper:
    """参数映射器
    
    根据噪声类型与强度映射至最优参数组合
    """
    
    def __init__(self):
        """初始化参数映射器"""
        # 参数映射表
        self.param_map = {
            'A': {
                'target_snr': 8.0,  # dB
                'speech_rate': 2.8,  # 字/秒
                'eq_strategy': 'none',  # 无EQ或轻微高频保护
                'alert_tone': 'standard',  # 标准提示音
                'repeat_mechanism': False  # 禁用重复机制
            },
            'B': {
                'target_snr': 8.0,
                'speech_rate': 3.4,
                'eq_strategy': 'EQ_A',  # 温和高频提升
                'alert_tone': 'standard',
                'repeat_mechanism': False
            },
            'C': {
                'target_snr': 6.0,
                'speech_rate': 2.8,
                'eq_strategy': 'EQ_B',  # 强调1-4kHz辅音
                'alert_tone': 'enhanced',  # 增强提示音
                'repeat_mechanism': True  # 启用重复机制
            },
            'D': {
                'target_snr': 6.0,
                'speech_rate': 2.8,
                'eq_strategy': 'EQ_B',
                'alert_tone': 'enhanced',
                'repeat_mechanism': True
            }
        }
        
        # 适老化模式参数调整
        self.aging_mode_adjustments = {
            'min_snr': 4.0,  # 最低SNR阈值
            'min_speech_rate': 2.2,  # 最低语速
            'default_speech_rate': 2.8,  # 默认语速
            'eq_preference': 'EQ_B',  # 优先使用EQ B
            'enable_alert_tone': True,  # 启用提示音
            'enable_repeat': True  # 启用重复机制
        }
    
    def get_parameters(self, noise_type, is_aging_mode=False):
        """获取参数组合
        
        Args:
            noise_type: 噪声类型 (A/B/C/D)
            is_aging_mode: 是否为适老化模式
            
        Returns:
            dict: 参数组合
        """
        # 获取基础参数
        params = self.param_map.get(noise_type, self.param_map['C']).copy()
        
        # 适老化模式参数调整
        if is_aging_mode:
            # 确保SNR不低于最小值
            params['target_snr'] = max(params['target_snr'], self.aging_mode_adjustments['min_snr'])
            # 确保语速不低于最小值
            params['speech_rate'] = max(params['speech_rate'], self.aging_mode_adjustments['min_speech_rate'])
            # 优先使用EQ B
            params['eq_strategy'] = self.aging_mode_adjustments['eq_preference']
            # 启用提示音和重复机制
            params['alert_tone'] = 'enhanced'
            params['repeat_mechanism'] = True
        
        return params
    
    def adjust_parameters(self, params, current_snr):
        """根据当前SNR调整参数
        
        Args:
            params: 当前参数组合
            current_snr: 当前SNR值
            
        Returns:
            dict: 调整后的参数组合
        """
        adjusted_params = params.copy()
        
        # SNR不足时的调整
        if current_snr < 3.0:
            # 触发提示模式
            adjusted_params['alert_tone'] = 'enhanced'
            adjusted_params['repeat_mechanism'] = True
            # 尝试提高SNR目标
            adjusted_params['target_snr'] = min(adjusted_params['target_snr'] + 2.0, 10.0)
        
        # SNR达标后的调整
        elif current_snr >= 8.0:
            # 可以适当提高语速
            adjusted_params['speech_rate'] = min(adjusted_params['speech_rate'] + 0.6, 3.4)
        
        return adjusted_params

class DynamicAdjuster:
    """动态调节器
    
    实现运行时参数平滑切换与自适应优化
    """
    
    def __init__(self):
        """初始化动态调节器"""
        self.smooth_time = 0.5  # 平滑切换时间 (秒)
        self.history_window = 3  # 历史窗口大小 (秒)
        self.parameter_history = deque(maxlen=self.history_window * 10)  # 假设10Hz采样
        self.current_params = None
        self.target_params = None
        self.transition_start_time = 0
    
    def set_target_parameters(self, target_params):
        """设置目标参数
        
        Args:
            target_params: 目标参数组合
        """
        if self.current_params is None:
            # 首次设置，直接应用
            self.current_params = target_params
            self.target_params = target_params
        else:
            # 开始平滑过渡
            self.target_params = target_params
            self.transition_start_time = time.time()
        
        # 记录参数历史
        self.parameter_history.append({
            'timestamp': time.time(),
            'params': target_params
        })
    
    def get_current_parameters(self):
        """获取当前参数（考虑平滑过渡）
        
        Returns:
            dict: 当前参数组合
        """
        if self.current_params == self.target_params:
            return self.current_params
        
        # 计算过渡进度
        elapsed = time.time() - self.transition_start_time
        progress = min(elapsed / self.smooth_time, 1.0)
        
        # 线性插值
        smoothed_params = {}
        for key, value in self.target_params.items():
            if isinstance(value, (int, float)):
                current_value = self.current_params.get(key, 0)
                smoothed_params[key] = current_value + (value - current_value) * progress
            else:
                # 对于非数值参数，直接切换
                smoothed_params[key] = value
        
        # 更新当前参数
        if progress >= 1.0:
            self.current_params = self.target_params
        
        return smoothed_params
    
    def calculate_snr(self, signal_level, noise_level):
        """计算SNR
        
        Args:
            signal_level: 信号电平 (dB)
            noise_level: 噪声电平 (dB)
            
        Returns:
            float: SNR值 (dB)
        """
        return signal_level - noise_level
    
    def adjust_gain(self, current_snr, target_snr, current_gain, max_gain=20.0):
        """调整增益
        
        Args:
            current_snr: 当前SNR (dB)
            target_snr: 目标SNR (dB)
            current_gain: 当前增益 (dB)
            max_gain: 最大增益 (dB)
            
        Returns:
            float: 调整后的增益 (dB)
        """
        gain_adjustment = target_snr - current_snr
        new_gain = current_gain + gain_adjustment
        
        # 限制增益范围
        new_gain = max(0.0, min(new_gain, max_gain))
        
        return new_gain

class SafetyConstraints:
    """安全约束管理
    
    确保输出符合声压、语速等安全边界
    """
    
    def __init__(self):
        """初始化安全约束管理器"""
        # 声压安全约束
        self.max_spl = 85.0  # 最大声压级 (dB SPL)
        self.min_spl = 40.0  # 最小声压级 (dB SPL)
        
        # 语速约束
        self.max_speech_rate = 3.4  # 最大语速 (字/秒)
        self.min_speech_rate = 2.2  # 最小语速 (字/秒)
        
        # EQ约束
        self.max_high_freq_gain = 6.0  # 最大高频增益 (dB)
        self.max_low_freq_attenuation = -12.0  # 最大低频衰减 (dB)
        
        # 增益约束
        self.max_gain = 20.0  # 最大增益 (dB)
        self.min_gain = 0.0  # 最小增益 (dB)
    
    def validate_parameters(self, params):
        """验证参数是否符合安全约束
        
        Args:
            params: 参数组合
            
        Returns:
            dict: 验证后的参数组合
        """
        validated_params = params.copy()
        
        # 验证语速
        if 'speech_rate' in params:
            validated_params['speech_rate'] = max(
                self.min_speech_rate,
                min(params['speech_rate'], self.max_speech_rate)
            )
        
        # 验证SNR目标
        if 'target_snr' in params:
            validated_params['target_snr'] = max(0.0, params['target_snr'])
        
        return validated_params
    
    def check_spl(self, spl):
        """检查声压级是否符合安全约束
        
        Args:
            spl: 声压级 (dB SPL)
            
        Returns:
            float: 调整后的声压级 (dB SPL)
        """
        return max(self.min_spl, min(spl, self.max_spl))
    
    def check_gain(self, gain):
        """检查增益是否符合安全约束
        
        Args:
            gain: 增益 (dB)
            
        Returns:
            float: 调整后的增益 (dB)
        """
        return max(self.min_gain, min(gain, self.max_gain))

class VoiceAdaptiveEngine:
    """语音自适应实时处理算法引擎
    
    具备"感知-计算-输出"闭环功能的算法引擎
    """
    
    def __init__(self):
        """初始化语音自适应引擎"""
        self.noise_classifier = NoiseClassifier()
        self.parameter_mapper = ParameterMapper()
        self.dynamic_adjuster = DynamicAdjuster()
        self.safety_constraints = SafetyConstraints()
        
        # 状态变量
        self.is_aging_mode = False
        self.current_noise_type = 'C'  # 默认噪声类型
        self.current_snr = 6.0  # 默认SNR
        self.current_gain = 0.0  # 默认增益
        self.current_spl = 70.0  # 默认声压级
        
        # 历史数据
        self.noise_history = deque(maxlen=30)  # 3秒历史 (10Hz采样)
        self.snr_history = deque(maxlen=30)
    
    def set_aging_mode(self, enabled):
        """设置适老化模式
        
        Args:
            enabled: 是否启用适老化模式
        """
        self.is_aging_mode = enabled
        # 重新计算参数
        self.update_parameters()
    
    def process_audio(self, audio_data):
        """处理音频数据
        
        Args:
            audio_data: 音频数据数组
            
        Returns:
            dict: 处理结果
        """
        # 计算音频特征
        features = self.noise_classifier.calculate_features(audio_data)
        
        # 分类噪声类型
        noise_type = self.noise_classifier.classify(features)
        
        # 估计噪声电平 (简化实现)
        noise_level = self._estimate_noise_level(audio_data)
        
        # 计算SNR
        signal_level = self.current_spl
        snr = self.dynamic_adjuster.calculate_snr(signal_level, noise_level)
        
        # 更新历史数据
        self.noise_history.append({
            'timestamp': time.time(),
            'type': noise_type,
            'level': noise_level
        })
        
        self.snr_history.append({
            'timestamp': time.time(),
            'value': snr
        })
        
        # 平滑噪声类型判断 (3秒窗口)
        recent_noise_types = [item['type'] for item in self.noise_history]
        recent_snr_values = [item['value'] for item in self.snr_history]
        
        # 计算最常见的噪声类型
        if recent_noise_types:
            noise_type_counts = {}
            for nt in recent_noise_types:
                noise_type_counts[nt] = noise_type_counts.get(nt, 0) + 1
            dominant_noise_type = max(noise_type_counts, key=noise_type_counts.get)
        else:
            dominant_noise_type = 'C'
        
        # 计算平均SNR
        if recent_snr_values:
            avg_snr = sum(recent_snr_values) / len(recent_snr_values)
        else:
            avg_snr = 6.0
        
        # 更新当前状态
        self.current_noise_type = dominant_noise_type
        self.current_snr = avg_snr
        
        # 更新参数
        self.update_parameters()
        
        # 获取当前参数
        current_params = self.dynamic_adjuster.get_current_parameters()
        
        # 调整增益
        target_snr = current_params.get('target_snr', 6.0)
        new_gain = self.dynamic_adjuster.adjust_gain(
            self.current_snr, 
            target_snr, 
            self.current_gain
        )
        
        # 检查增益安全
        new_gain = self.safety_constraints.check_gain(new_gain)
        self.current_gain = new_gain
        
        # 计算新的声压级
        new_spl = noise_level + target_snr
        new_spl = self.safety_constraints.check_spl(new_spl)
        self.current_spl = new_spl
        
        return {
            'noise_type': self.current_noise_type,
            'snr': self.current_snr,
            'parameters': current_params,
            'gain': self.current_gain,
            'spl': self.current_spl
        }
    
    def update_parameters(self):
        """更新参数"""
        # 获取基础参数
        base_params = self.parameter_mapper.get_parameters(
            self.current_noise_type, 
            self.is_aging_mode
        )
        
        # 根据当前SNR调整参数
        adjusted_params = self.parameter_mapper.adjust_parameters(
            base_params, 
            self.current_snr
        )
        
        # 验证参数安全性
        validated_params = self.safety_constraints.validate_parameters(adjusted_params)
        
        # 设置目标参数
        self.dynamic_adjuster.set_target_parameters(validated_params)
    
    def _estimate_noise_level(self, audio_data):
        """估计噪声电平
        
        Args:
            audio_data: 音频数据数组
            
        Returns:
            float: 噪声电平 (dB)
        """
        # 简化实现，实际应使用更复杂的噪声估计算法
        rms = np.sqrt(np.mean(np.square(audio_data)))
        if rms == 0:
            return 40.0  # 最小噪声电平
        noise_level = 20 * np.log10(rms / 0.00002)
        return max(40.0, min(85.0, noise_level))
    
    def get_status(self):
        """获取当前状态
        
        Returns:
            dict: 当前状态
        """
        current_params = self.dynamic_adjuster.get_current_parameters()
        
        return {
            'is_aging_mode': self.is_aging_mode,
            'current_noise_type': self.current_noise_type,
            'current_snr': self.current_snr,
            'current_gain': self.current_gain,
            'current_spl': self.current_spl,
            'current_parameters': current_params
        }

if __name__ == "__main__":
    """示例使用"""
    engine = VoiceAdaptiveEngine()
    
    # 启用适老化模式
    engine.set_aging_mode(True)
    
    # 模拟音频数据（随机噪声）
    sample_rate = 44100
    duration = 1.0  # 1秒
    
    print("模拟医院大厅噪声环境下的语音自适应处理...")
    print("=" * 60)
    
    # 模拟不同噪声环境
    noise_environments = [
        ('A', 60.0),  # 安静平稳背景型
        ('B', 62.5),  # 安静稳态人声学
        ('C', 70.0),  # 嘈杂稳态人声型
        ('D', 77.5)   # 嘈杂复合干扰型
    ]
    
    for noise_type, noise_level in noise_environments:
        print(f"\n模拟{noise_type}类噪声环境 (噪声电平: {noise_level} dB(A))")
        
        # 生成模拟音频数据
        # 不同噪声类型的音频特征不同
        if noise_type == 'A':
            # 安静平稳背景噪声
            audio_data = np.random.normal(0, 0.01, int(sample_rate * duration))
        elif noise_type == 'B':
            # 安静稳态人声噪声
            audio_data = np.random.normal(0, 0.02, int(sample_rate * duration))
        elif noise_type == 'C':
            # 嘈杂稳态人声噪声
            audio_data = np.random.normal(0, 0.05, int(sample_rate * duration))
        else:  # D
            # 嘈杂复合干扰噪声
            audio_data = np.random.normal(0, 0.08, int(sample_rate * duration))
        
        # 处理音频
        result = engine.process_audio(audio_data)
        
        # 打印结果
        print(f"识别噪声类型: {result['noise_type']}")
        print(f"当前SNR: {result['snr']:.2f} dB")
        print(f"目标SNR: {result['parameters']['target_snr']:.2f} dB")
        print(f"语速: {result['parameters']['speech_rate']:.1f} 字/秒")
        print(f"EQ策略: {result['parameters']['eq_strategy']}")
        print(f"提示音: {result['parameters']['alert_tone']}")
        print(f"重复机制: {'启用' if result['parameters']['repeat_mechanism'] else '禁用'}")
        print(f"调整增益: {result['gain']:.2f} dB")
        print(f"输出声压级: {result['spl']:.2f} dB SPL")
    
    print("\n" + "=" * 60)
    print("语音自适应处理模拟完成！")
