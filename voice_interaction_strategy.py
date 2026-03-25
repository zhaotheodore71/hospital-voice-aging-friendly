#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于"感知习惯"的语音交互策略引擎

本模块实现了基于老年用户感知习惯的语音交互策略引擎，重点解决首词丢失、回溯性思考、语速适应等问题，
为医院自助终端提供符合老年用户认知特点的语音交互体验。
"""

import time
from collections import deque

class AttentionGuideModule:
    """注意力引导模块
    
    实现首词效应保护机制，减少首词丢失现象
    """
    
    def __init__(self):
        """初始化注意力引导模块"""
        # 提示音参数
        self.alert_tone_duration = 0.3  # 提示音时长（秒）
        self.alert_tone_frequency = 1200  # 提示音频率（Hz）
        self.alert_tone_volume = 0.8  # 提示音音量（相对主语音）
        
        # 静默期参数
        self.silence_duration_base = 0.4  # 基础静默期（秒）
        self.silence_duration_max = 0.8  # 最大静默期（秒）
        self.silence_duration_min = 0.3  # 最小静默期（秒）
        
        # 首词增强参数
        self.first_word_volume_boost = 1.02  # 首词音量提升（倍）
        self.first_word_duration_boost = 1.15  # 首词时长延长（倍）
        
        # 注意力状态
        self.attention_state = "normal"  # normal, distracted, focused
        self.attention_history = deque(maxlen=10)  # 最近10次交互的注意力状态
    
    def calculate_silence_duration(self, noise_level):
        """根据噪声水平计算静默期时长
        
        Args:
            noise_level: 噪声电平（dB）
            
        Returns:
            float: 静默期时长（秒）
        """
        # 噪声越大，静默期越长
        if noise_level < 60:
            return self.silence_duration_min
        elif noise_level < 70:
            return self.silence_duration_base
        else:
            # 线性映射到最大静默期
            ratio = min((noise_level - 70) / 10, 1.0)
            return self.silence_duration_base + ratio * (self.silence_duration_max - self.silence_duration_base)
    
    def generate_attention_guide(self, text, noise_level):
        """生成注意力引导序列
        
        Args:
            text: 待播报文本
            noise_level: 噪声电平（dB）
            
        Returns:
            dict: 注意力引导序列
        """
        # 计算静默期时长
        silence_duration = self.calculate_silence_duration(noise_level)
        
        # 首词处理
        words = text.split()
        if len(words) > 0:
            # 首词增强
            enhanced_first_word = words[0]
            # 首词冗余（对于重要指令）
            if len(words) >= 2 and words[0] in ["请", "请您"]:
                # 重复关键动词
                if len(words) >= 3:
                    redundant_text = f"{words[0]} {words[1]} {words[2]}，{text}"
                else:
                    redundant_text = text
            else:
                redundant_text = text
        else:
            redundant_text = text
        
        return {
            "alert_tone": {
                "duration": self.alert_tone_duration,
                "frequency": self.alert_tone_frequency,
                "volume": self.alert_tone_volume
            },
            "silence_duration": silence_duration,
            "enhanced_text": redundant_text,
            "first_word_enhancement": {
                "volume_boost": self.first_word_volume_boost,
                "duration_boost": self.first_word_duration_boost
            }
        }
    
    def update_attention_state(self, user_behavior):
        """更新注意力状态
        
        Args:
            user_behavior: 用户行为（repeat, hesitation, normal）
        """
        # 根据用户行为更新注意力状态
        if user_behavior == "repeat":
            self.attention_state = "distracted"
        elif user_behavior == "hesitation":
            self.attention_state = "distracted"
        else:
            self.attention_state = "normal"
        
        # 记录注意力状态历史
        self.attention_history.append(self.attention_state)
    
    def get_attention_adjustment(self):
        """获取注意力调整参数
        
        Returns:
            dict: 注意力调整参数
        """
        # 分析注意力历史
        distracted_count = sum(1 for state in self.attention_history if state == "distracted")
        
        # 根据注意力状态调整参数
        if distracted_count >= 3:
            # 用户注意力不集中，增强引导
            return {
                "alert_tone_boost": 1.2,
                "silence_duration_boost": 1.5,
                "first_word_boost": 1.1
            }
        else:
            return {
                "alert_tone_boost": 1.0,
                "silence_duration_boost": 1.0,
                "first_word_boost": 1.0
            }

class SpeechRhythmOptimizer:
    """语音节奏优化模块
    
    实现智能语速调整、停顿与节奏设计、回溯性思考支持
    """
    
    def __init__(self):
        """初始化语音节奏优化模块"""
        # 语速参数
        self.min_speech_rate = 2.2  # 最小语速（字/秒）
        self.max_speech_rate = 3.4  # 最大语速（字/秒）
        self.default_speech_rate = 2.8  # 默认语速（字/秒）
        
        # 停顿参数
        self.minor_pause_duration = 0.15  # 微幅停顿（秒）
        self.sentence_pause_min = 0.15  # 句间最小停顿（秒）
        self.sentence_pause_max = 0.4  # 句间最大停顿（秒）
        
        # 个性化语速历史
        self.user_speech_rate_history = {}
    
    def calculate_speech_rate(self, context_complexity, noise_level, user_id=None):
        """计算语速
        
        Args:
            context_complexity: 上下文复杂度（1-5，越高越复杂）
            noise_level: 噪声电平（dB）
            user_id: 用户ID（用于个性化）
            
        Returns:
            float: 语速（字/秒）
        """
        # 基础语速根据复杂度调整
        if context_complexity <= 2:
            base_rate = min(self.max_speech_rate, self.default_speech_rate + 0.4)
        elif context_complexity >= 4:
            base_rate = max(self.min_speech_rate, self.default_speech_rate - 0.4)
        else:
            base_rate = self.default_speech_rate
        
        # 噪声越大，语速越慢
        if noise_level > 70:
            noise_adjustment = max(-0.6, (70 - noise_level) / 20)
            base_rate = max(self.min_speech_rate, base_rate + noise_adjustment)
        
        # 应用个性化语速
        if user_id and user_id in self.user_speech_rate_history:
            user_history = self.user_speech_rate_history[user_id]
            if user_history:
                # 取用户历史语速的平均值
                avg_user_rate = sum(user_history) / len(user_history)
                # 平滑过渡到个性化语速
                base_rate = base_rate * 0.7 + avg_user_rate * 0.3
        
        # 确保语速在有效范围内
        return max(self.min_speech_rate, min(self.max_speech_rate, base_rate))
    
    def optimize_pauses(self, text, context_complexity):
        """优化停顿
        
        Args:
            text: 待播报文本
            context_complexity: 上下文复杂度（1-5）
            
        Returns:
            list: 带停顿标记的文本片段
        """
        # 分割句子
        sentences = text.split('，')
        optimized_segments = []
        
        # 根据复杂度调整句间停顿
        sentence_pause = self.sentence_pause_min + \
            (self.sentence_pause_max - self.sentence_pause_min) * \
            (context_complexity - 1) / 4
        
        for i, sentence in enumerate(sentences):
            # 处理句子内部的停顿
            words = sentence.split()
            if len(words) > 0:
                sentence_segments = []
                for j, word in enumerate(words):
                    sentence_segments.append(word)
                    # 在关键动词/对象处添加微幅停顿
                    if j < len(words) - 1 and self._is_keyword(word):
                        sentence_segments.append({"pause": self.minor_pause_duration})
                optimized_segments.extend(sentence_segments)
            
            # 在句子间添加停顿
            if i < len(sentences) - 1:
                optimized_segments.append({"pause": sentence_pause})
        
        return optimized_segments
    
    def _is_keyword(self, word):
        """判断是否为关键词
        
        Args:
            word: 词语
            
        Returns:
            bool: 是否为关键词
        """
        keywords = ["请", "插入", "选择", "确认", "输入", "点击", "返回", "下一步"]
        return word in keywords
    
    def support_retrospective_thinking(self, text):
        """支持回溯性思考
        
        Args:
            text: 待播报文本
            
        Returns:
            list: 分段后的文本
        """
        # 将长文本分段
        words = text.split()
        segments = []
        current_segment = []
        
        for word in words:
            current_segment.append(word)
            # 每7个字左右分段
            if len(current_segment) >= 7:
                segments.append(' '.join(current_segment))
                current_segment = []
        
        if current_segment:
            segments.append(' '.join(current_segment))
        
        # 为每个分段添加关键词重复
        enhanced_segments = []
        for i, segment in enumerate(segments):
            # 提取关键词
            keywords = [word for word in segment.split() if self._is_keyword(word)]
            if keywords and i > 0:
                # 在当前分段开头重复前一分段的关键词
                prev_keywords = [word for word in segments[i-1].split() if self._is_keyword(word)]
                if prev_keywords:
                    enhanced_segment = f"{prev_keywords[0]}，{segment}"
                    enhanced_segments.append(enhanced_segment)
                else:
                    enhanced_segments.append(segment)
            else:
                enhanced_segments.append(segment)
        
        return enhanced_segments
    
    def update_user_speech_rate(self, user_id, speech_rate, feedback):
        """更新用户语速偏好
        
        Args:
            user_id: 用户ID
            speech_rate: 当前语速
            feedback: 用户反馈（fast, slow, good）
        """
        if user_id not in self.user_speech_rate_history:
            self.user_speech_rate_history[user_id] = []
        
        # 根据反馈调整语速
        if feedback == "fast":
            adjusted_rate = max(self.min_speech_rate, speech_rate - 0.2)
        elif feedback == "slow":
            adjusted_rate = min(self.max_speech_rate, speech_rate + 0.2)
        else:  # good
            adjusted_rate = speech_rate
        
        # 记录调整后的语速
        self.user_speech_rate_history[user_id].append(adjusted_rate)
        # 只保留最近10次记录
        if len(self.user_speech_rate_history[user_id]) > 10:
            self.user_speech_rate_history[user_id] = self.user_speech_rate_history[user_id][-10:]

class DialogueManagementModule:
    """话术管理模块
    
    实现短句串列模式、话术库设计、上下文感知
    """
    
    def __init__(self):
        """初始化话术管理模块"""
        # 话术库
        self.dialogue_templates = {
            "greeting": "您好，欢迎使用自助服务终端",
            "insert_card": "请插入您的就诊卡",
            "select_service": "请选择您需要的服务",
            "enter_id": "请输入您的身份证号",
            "confirm_info": "请确认您的个人信息",
            "payment": "请选择支付方式",
            "success": "操作成功，祝您健康",
            "error": "操作失败，请重试",
            "repeat": "请重复您的操作",
            "help": "需要人工帮助吗"
        }
        
        # 场景映射
        self.scene_templates = {
            "registration": ["greeting", "insert_card", "select_service", "enter_id", "confirm_info", "success"],
            "payment": ["greeting", "insert_card", "select_service", "confirm_info", "payment", "success"],
            "inquiry": ["greeting", "insert_card", "select_service", "enter_id", "confirm_info", "success"]
        }
        
        # 用户历史
        self.user_history = {}
    
    def get_dialogue(self, scene, step, user_id=None):
        """获取话术
        
        Args:
            scene: 场景（registration, payment, inquiry）
            step: 步骤索引
            user_id: 用户ID
            
        Returns:
            str: 话术文本
        """
        # 获取场景模板
        if scene not in self.scene_templates:
            scene = "registration"  # 默认场景
        
        template_sequence = self.scene_templates[scene]
        if step < len(template_sequence):
            template_key = template_sequence[step]
            dialogue = self.dialogue_templates.get(template_key, "请按照屏幕提示操作")
            
            # 应用上下文感知
            if user_id:
                dialogue = self._apply_context_awareness(dialogue, user_id, scene, step)
            
            return dialogue
        else:
            return self.dialogue_templates.get("success", "操作成功")
    
    def _apply_context_awareness(self, dialogue, user_id, scene, step):
        """应用上下文感知
        
        Args:
            dialogue: 原始话术
            user_id: 用户ID
            scene: 场景
            step: 步骤
            
        Returns:
            str: 上下文感知后的话术
        """
        # 初始化用户历史
        if user_id not in self.user_history:
            self.user_history[user_id] = {
                "scenes": [],
                "steps": [],
                "errors": 0
            }
        
        # 更新用户历史
        self.user_history[user_id]["scenes"].append(scene)
        self.user_history[user_id]["steps"].append(step)
        
        # 检查错误次数
        if "error" in dialogue:
            self.user_history[user_id]["errors"] += 1
        
        # 根据用户历史调整话术
        user_data = self.user_history[user_id]
        
        # 如果用户多次操作失败，提供更详细的指导
        if user_data["errors"] >= 2:
            if "请重试" in dialogue:
                dialogue = "操作失败，请检查您的操作是否正确，或点击帮助按钮获取 assistance"
        
        # 如果用户多次访问同一场景，简化话术
        scene_count = user_data["scenes"].count(scene)
        if scene_count > 2:
            if "欢迎使用" in dialogue:
                dialogue = "您好"
        
        return dialogue
    
    def create_short_sentences(self, text):
        """创建短句串列
        
        Args:
            text: 长文本
            
        Returns:
            list: 短句列表
        """
        # 按标点分割
        sentences = []
        current_sentence = []
        
        for char in text:
            current_sentence.append(char)
            if char in ["，", "。", "！", "？"]:
                sentence = ''.join(current_sentence).strip()
                if sentence:
                    sentences.append(sentence)
                current_sentence = []
        
        if current_sentence:
            sentence = ''.join(current_sentence).strip()
            if sentence:
                sentences.append(sentence)
        
        # 确保每个句子不超过7字
        short_sentences = []
        for sentence in sentences:
            words = sentence.split()
            if len(words) <= 7:
                short_sentences.append(sentence)
            else:
                # 分割长句子
                for i in range(0, len(words), 7):
                    short_sentence = ' '.join(words[i:i+7])
                    short_sentences.append(short_sentence)
        
        return short_sentences

class MultimodalInteractionModule:
    """多模态交互模块
    
    实现视觉反馈增强、触觉反馈设计、方言支持
    """
    
    def __init__(self):
        """初始化多模态交互模块"""
        # 视觉反馈参数
        self.text_display_duration = 3.0  # 文本显示时长（秒）
        self.icon_animation_duration = 1.0  # 图标动画时长（秒）
        
        # 触觉反馈参数
        self.confirmation_vibration_duration = 0.1  # 确认振动时长（秒）
        self.operation_vibration_duration = 0.05  # 操作振动时长（秒）
        self.vibration_intensity = 0.7  # 振动强度（0-1）
        
        # 方言支持
        self.supported_dialects = ["mandarin", "cantonese", "sichuan", "shanghai"]
        self.default_dialect = "mandarin"
    
    def generate_multimodal_feedback(self, dialogue, feedback_type):
        """生成多模态反馈
        
        Args:
            dialogue: 话术文本
            feedback_type: 反馈类型（confirmation, operation, error）
            
        Returns:
            dict: 多模态反馈配置
        """
        feedback = {
            "visual": {
                "text": dialogue,
                "display_duration": self.text_display_duration,
                "icon": self._get_icon_for_feedback(feedback_type)
            },
            "haptic": None
        }
        
        # 添加触觉反馈
        if feedback_type == "confirmation":
            feedback["haptic"] = {
                "duration": self.confirmation_vibration_duration,
                "intensity": self.vibration_intensity
            }
        elif feedback_type == "operation":
            feedback["haptic"] = {
                "duration": self.operation_vibration_duration,
                "intensity": self.vibration_intensity * 0.5
            }
        
        return feedback
    
    def _get_icon_for_feedback(self, feedback_type):
        """获取反馈类型对应的图标
        
        Args:
            feedback_type: 反馈类型
            
        Returns:
            str: 图标名称
        """
        icon_map = {
            "confirmation": "checkmark",
            "operation": "info",
            "error": "warning",
            "help": "question"
        }
        return icon_map.get(feedback_type, "info")
    
    def switch_dialect(self, dialect):
        """切换方言
        
        Args:
            dialect: 方言代码
            
        Returns:
            bool: 是否切换成功
        """
        if dialect in self.supported_dialects:
            self.default_dialect = dialect
            return True
        else:
            return False

class VoiceInteractionStrategyEngine:
    """语音交互策略引擎
    
    集成注意力引导、语音节奏优化、话术管理、多模态交互等模块
    """
    
    def __init__(self):
        """初始化语音交互策略引擎"""
        self.attention_guide = AttentionGuideModule()
        self.speech_rhythm = SpeechRhythmOptimizer()
        self.dialogue_manager = DialogueManagementModule()
        self.multimodal = MultimodalInteractionModule()
        
        # 系统状态
        self.current_scene = "registration"
        self.current_step = 0
        self.user_id = None
        self.noise_level = 65.0  # 默认噪声电平
    
    def set_scene(self, scene):
        """设置场景
        
        Args:
            scene: 场景名称
        """
        self.current_scene = scene
        self.current_step = 0
    
    def set_user_id(self, user_id):
        """设置用户ID
        
        Args:
            user_id: 用户ID
        """
        self.user_id = user_id
    
    def set_noise_level(self, noise_level):
        """设置噪声电平
        
        Args:
            noise_level: 噪声电平（dB）
        """
        self.noise_level = noise_level
    
    def get_next_interaction(self, user_behavior="normal", context_complexity=3):
        """获取下一次交互策略
        
        Args:
            user_behavior: 用户行为（normal, repeat, hesitation）
            context_complexity: 上下文复杂度（1-5）
            
        Returns:
            dict: 交互策略
        """
        # 更新注意力状态
        self.attention_guide.update_attention_state(user_behavior)
        
        # 获取话术
        dialogue = self.dialogue_manager.get_dialogue(
            self.current_scene, 
            self.current_step, 
            self.user_id
        )
        
        # 生成短句串列
        short_sentences = self.dialogue_manager.create_short_sentences(dialogue)
        
        # 处理每个短句
        interaction_strategy = {
            "dialogue": dialogue,
            "short_sentences": short_sentences,
            "segments": [],
            "multimodal_feedback": []
        }
        
        for i, sentence in enumerate(short_sentences):
            # 生成注意力引导
            attention_guide = self.attention_guide.generate_attention_guide(
                sentence, 
                self.noise_level
            )
            
            # 计算语速
            speech_rate = self.speech_rhythm.calculate_speech_rate(
                context_complexity, 
                self.noise_level, 
                self.user_id
            )
            
            # 优化停顿
            pause_optimized = self.speech_rhythm.optimize_pauses(
                sentence, 
                context_complexity
            )
            
            # 生成多模态反馈
            feedback_type = "operation" if i < len(short_sentences) - 1 else "confirmation"
            multimodal_feedback = self.multimodal.generate_multimodal_feedback(
                sentence, 
                feedback_type
            )
            
            # 支持回溯性思考
            if len(short_sentences) > 1:
                retrospective_support = self.speech_rhythm.support_retrospective_thinking(sentence)
            else:
                retrospective_support = [sentence]
            
            # 添加到交互策略
            interaction_strategy["segments"].append({
                "text": sentence,
                "attention_guide": attention_guide,
                "speech_rate": speech_rate,
                "pause_optimized": pause_optimized,
                "retrospective_support": retrospective_support
            })
            
            interaction_strategy["multimodal_feedback"].append(multimodal_feedback)
        
        # 更新步骤
        self.current_step += 1
        
        return interaction_strategy
    
    def process_user_feedback(self, feedback):
        """处理用户反馈
        
        Args:
            feedback: 用户反馈（fast, slow, good, repeat, help）
        """
        # 获取当前语速
        current_rate = self.speech_rhythm.default_speech_rate
        
        # 更新用户语速偏好
        if self.user_id and feedback in ["fast", "slow", "good"]:
            self.speech_rhythm.update_user_speech_rate(
                self.user_id, 
                current_rate, 
                feedback
            )
        
        # 如果用户请求重复，重置步骤
        if feedback == "repeat" and self.current_step > 0:
            self.current_step -= 1
    
    def get_status(self):
        """获取当前状态
        
        Returns:
            dict: 当前状态
        """
        return {
            "current_scene": self.current_scene,
            "current_step": self.current_step,
            "user_id": self.user_id,
            "noise_level": self.noise_level,
            "attention_state": self.attention_guide.attention_state
        }

if __name__ == "__main__":
    """示例使用"""
    engine = VoiceInteractionStrategyEngine()
    
    # 设置场景和用户
    engine.set_scene("registration")
    engine.set_user_id("user123")
    engine.set_noise_level(70.0)  # 模拟嘈杂环境
    
    print("模拟医院自助终端语音交互策略...")
    print("=" * 60)
    
    # 模拟完整的挂号流程
    for i in range(5):
        print(f"\n步骤 {i+1}:")
        
        # 获取交互策略
        strategy = engine.get_next_interaction(
            user_behavior="normal",
            context_complexity=3
        )
        
        # 打印结果
        print(f"话术: {strategy['dialogue']}")
        print(f"短句串列: {strategy['short_sentences']}")
        
        for j, segment in enumerate(strategy['segments']):
            print(f"  片段 {j+1}:")
            print(f"    文本: {segment['text']}")
            print(f"    语速: {segment['speech_rate']:.1f} 字/秒")
            print(f"    静默期: {segment['attention_guide']['silence_duration']:.2f} 秒")
            print(f"    回溯支持: {segment['retrospective_support']}")
        
        # 模拟用户反馈
        if i == 2:  # 模拟用户觉得语速快
            engine.process_user_feedback("fast")
            print("  用户反馈: 语速太快")
        elif i == 3:  # 模拟用户请求重复
            engine.process_user_feedback("repeat")
            print("  用户反馈: 请求重复")
    
    print("\n" + "=" * 60)
    print("语音交互策略模拟完成！")
