# recommendation_engine.py
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Tuple, Optional

class PersonalizedRecommender:
    """
    محرك التوصيات الشخصي الذكي
    يدمج بين:
    - نموذج التعلم الآلي
    - قواعد المعرفة الطبية
    - التاريخ الشخصي للطفل
    - العوامل السياقية
    """
    
    def __init__(self, model_path='recommendation_model.pkl', 
                 scaler_path='scaler.pkl',
                 encoders_path='label_encoders.pkl',
                 rec_encoder_path='rec_level_encoder.pkl'):
        """تهيئة المحرك"""
        print("🚀 تهيئة محرك التوصيات الشخصي...")
        
        self.model = joblib.load(model_path)
        self.scaler = joblib.load(scaler_path)
        self.label_encoders = joblib.load(encoders_path)
        self.rec_encoder = joblib.load(rec_encoder_path)
        
        # الحصول على أسماء الميزات من الـ scaler (تم حفظها أثناء التدريب)
        # أسماء الميزات بالترتيب الصحيح المستخدم أثناء التدريب
        self.feature_names = [
    'Age_Months',
    'Weight_Kg',
    'Height_Cm',
    'Temperature_C',
    'Heart_Rate_BPM',
    'Breathing_Rate',
    'Oxygen_Level',
    'Movement_Level',
    'Sleep_Duration_Hours',
    'Last_Feed_Hours',
    'Last_Sleep_Hours',
    'Last_Diaper_Hours',
    'Cry_Intensity',

    'Temp_Heart_Ratio',
    'Temp_Breathing_Ratio',
    'Cry_Intensity_Temp',
    'Cry_Intensity_Heart',
    'Feed_Sleep_Interaction',
    'Feed_Diaper_Interaction',

    'Hour',
    'Risk_Score',

    'MFCC_1',
    'MFCC_2',
    'MFCC_3',
    'MFCC_4',
    'MFCC_5',
    'MFCC_6',
    'MFCC_7',
    'MFCC_8',
    'MFCC_9',
    'MFCC_10',
    'MFCC_11',
    'MFCC_12',
    'MFCC_13',

    'Gender_Enc',
    'Allergies_Enc',
    'Cry_Type_Enc',
    'Cry_Reason_Enc',
    'Age_Group_Enc',

    'IsNight',
    'IsWeekend',
    'Is_Fever',
    'Is_High_Fever',
    'Is_Tachycardia',
    'Is_Tachypnea',
    'Is_Low_Oxygen'
]

        print(f"📊 عدد الميزات المتوقعة: {len(self.feature_names)}")
        # تخزين تاريخ كل طفل (آخر 20 حدث)
        self.infant_history = defaultdict(list)
        
        # قاعدة معرفية للتوصيات المخصصة
        self.recommendation_templates = {
            0: {  # روتيني
                'ar': "👶 {baby_name} بحالة جيدة. {custom_advice}",
                'en': "👶 {baby_name} is doing well. {custom_advice}"
            },
            1: {  # انتباه
                'ar': "⚠️ يحتاج {baby_name} إلى انتباه: {reason}. {action}",
                'en': "⚠️ {baby_name} needs attention: {reason}. {action}"
            },
            2: {  # عاجل
                'ar': "🔔 تنبيه عاجل لـ {baby_name}: {reason}. اتخذ الإجراء التالي فوراً: {action}",
                'en': "🔔 Urgent alert for {baby_name}: {reason}. Take immediate action: {action}"
            },
            3: {  # طارئ
                'ar': "🚨 حالة طارئة! {baby_name}: {reason}. اتصل بالطبيب فوراً! {action}",
                'en': "🚨 Emergency! {baby_name}: {reason}. Contact doctor immediately! {action}"
            },
            4: {  # حالة طوارئ قصوى
                'ar': "🆘 طوارئ قصوى! {baby_name}: {reason}. توجه لأقرب مستشفى فوراً! {action}",
                'en': "🆘 Extreme Emergency! {baby_name}: {reason}. Go to nearest hospital NOW! {action}"
            }
        }
        
        # أسباب كل فئة
        self.reason_mapping = {
            'fever': 'ارتفاع درجة الحرارة',
            'high_fever': 'حرارة عالية جداً',
            'hunger': 'الجوع',
            'sleep': 'النعاس والتعب',
            'colic': 'المغص',
            'pain': 'ألم',
            'breathing': 'صعوبة في التنفس',
            'heart_rate': 'اضطراب في نبضات القلب',
            'diaper': 'حفاض مبلل أو متسخ'
        }
        
        # إجراءات مقترحة
        self.action_mapping = {
            'fever': 'أعط خافض حرارة حسب الوزن، خفف الملابس، راقب الحرارة كل 30 دقيقة',
            'high_fever': 'اتصل بالطبيب فوراً، استخدم كمادات فاترة، لا تلبس الطفل ملابس ثقيلة',
            'hunger': 'أرضع الطفل فوراً، تأكد من التجشؤ بعد الرضاعة',
            'sleep': 'هيئ بيئة هادئة ومظلمة، قم بتهدئة الطفل',
            'colic': 'قم بتدليك البطن بحركات دائرية، حرك رجليه كالدراجة، جرب حمام دافئ',
            'pain': 'افحص جسد الطفل، إذا استمر الألم استشر الطبيب',
            'breathing': 'تأكد من مجرى الهواء، إذا استمرت المشكلة توجه للطوارئ',
            'heart_rate': 'راقب العلامات الحيوية، استشر الطبيب فوراً',
            'diaper': 'غير الحفاض ونظف المنطقة جيداً، استخدم كريم واقي'
        }
        
        print("✅ محرك التوصيات جاهز للعمل")
    
    def _safe_encode(self, encoder, value, default=None):
    

    # تحويل None إلى string
        if value is None:
            value = "None"

        value = str(value)

    # لو الـ default غير صالح
        if default is None or default not in encoder.classes_:
            default = encoder.classes_[0]

    # لو القيمة غير موجودة
        if value not in encoder.classes_:

            print(f"⚠️ القيمة '{value}' غير موجودة")
            print(f"✅ سيتم استخدام '{default}' بدلاً منها")

            value = default

        return encoder.transform([value])[0]
    
    def extract_features(self, infant_data: Dict) -> pd.DataFrame:
        """
        استخراج جميع الميزات الـ 46 المطلوبة للنموذج
        بناءً على البيانات المدخلة
        """
        # ========================================
        # 1. الميزات الأساسية المباشرة
        # ========================================
        age = infant_data.get('Age_Months', 6)
        weight = infant_data.get('Weight_Kg', 6.0)
        height = infant_data.get('Height_Cm', 60)
        temp = infant_data.get('Temperature_C', 37.0)
        heart = infant_data.get('Heart_Rate_BPM', 130)
        breathing = infant_data.get('Breathing_Rate', 40)
        oxygen = infant_data.get('Oxygen_Level', 98)
        movement = infant_data.get('Movement_Level', 0.3)
        sleep_duration = infant_data.get('Sleep_Duration_Hours', 0)
        last_feed = infant_data.get('Last_Feed_Hours', 2)
        last_sleep = infant_data.get('Last_Sleep_Hours', 1.5)
        last_diaper = infant_data.get('Last_Diaper_Hours', 1)
        cry_intensity = infant_data.get('Cry_Intensity', 0.5)
        hour = infant_data.get('Hour', datetime.now().hour)
        
        # ========================================
        # 2. حساب الميزات المشتقة (Feature Engineering)
        # ========================================
        temp_heart_ratio = temp / heart if heart > 0 else 0
        temp_breathing_ratio = temp / breathing if breathing > 0 else 0
        cry_intensity_temp = cry_intensity * temp
        cry_intensity_heart = cry_intensity * heart
        feed_sleep_interaction = last_feed * last_sleep
        feed_diaper_interaction = last_feed * last_diaper
        
        # ========================================
        # 3. مؤشرات الخطر
        # ========================================
        is_fever = 1 if temp >= 38.0 else 0
        is_high_fever = 1 if temp >= 39.0 else 0
        is_tachycardia = 1 if heart > 160 else 0
        is_tachypnea = 1 if breathing > 60 else 0
        is_low_oxygen = 1 if oxygen < 94 else 0
        
        risk_score = (
            is_high_fever * 4 +
            is_tachycardia * 2 +
            is_tachypnea * 2 +
            is_low_oxygen * 3
        )
        
        # ========================================
        # 4. الميزات الفئوية المشفرة
        # ========================================
        # Gender
        gender = infant_data.get('Gender', 'Male')
        gender_enc = self._safe_encode(self.label_encoders['Gender'], gender, 'Male')
        
        # Allergies
        allergies = infant_data.get('Allergies', 'None')

        allergies_enc = self._safe_encode(
    self.label_encoders['Allergies'],
    allergies,
    'None'
)
        
        # Cry Type
        cry_type = infant_data.get('Cry_Type', 'Hunger')
        cry_type_enc = self._safe_encode(self.label_encoders['Cry_Type'], cry_type, 'Hunger')
        
        # Cry Reason
        cry_reason = infant_data.get('Cry_Reason', 'routine')
        cry_reason_enc = self._safe_encode(self.label_encoders['Cry_Reason'], cry_reason, 'routine')
        
        # Age Group
        if age < 3:
            age_group = '0-3m'
        elif age < 6:
            age_group = '3-6m'
        elif age < 12:
            age_group = '6-12m'
        else:
            age_group = '12-24m'
        age_group_enc = self._safe_encode(self.label_encoders['Age_Group'], age_group, '0-3m')
        
        # ========================================
        # 5. ميزات الوقت
        # ========================================
        is_night = 1 if (hour >= 22 or hour <= 5) else 0
        is_weekend = infant_data.get('IsWeekend', 0)  # يمكن تحديدها من التاريخ
        
        # ========================================
        # 6. ميزات MFCC (افتراضية إن لم تكن موجودة)
        # ========================================
        mfcc_features = []
        for i in range(1, 14):
            mfcc_key = f'MFCC_{i}'
            mfcc_features.append(infant_data.get(mfcc_key, 0.0))
        
        # ========================================
        # 7. تجميع كل الميزات حسب الترتيب الموجود في self.feature_names
        # ========================================
        # نقوم بإنشاء قاموس يربط اسم الميزة بقيمتها
        feature_dict = {
            'Age_Months': age,
            'Weight_Kg': weight,
            'Height_Cm': height,
            'Temperature_C': temp,
            'Heart_Rate_BPM': heart,
            'Breathing_Rate': breathing,
            'Oxygen_Level': oxygen,
            'Movement_Level': movement,
            'Sleep_Duration_Hours': sleep_duration,
            'Last_Feed_Hours': last_feed,
            'Last_Sleep_Hours': last_sleep,
            'Last_Diaper_Hours': last_diaper,
            'Cry_Intensity': cry_intensity,
            'Temp_Heart_Ratio': temp_heart_ratio,
            'Temp_Breathing_Ratio': temp_breathing_ratio,
            'Cry_Intensity_Temp': cry_intensity_temp,
            'Cry_Intensity_Heart': cry_intensity_heart,
            'Feed_Sleep_Interaction': feed_sleep_interaction,
            'Feed_Diaper_Interaction': feed_diaper_interaction,
            'Hour': hour,
            'Risk_Score': risk_score,
            'MFCC_1': mfcc_features[0],
            'MFCC_2': mfcc_features[1],
            'MFCC_3': mfcc_features[2],
            'MFCC_4': mfcc_features[3],
            'MFCC_5': mfcc_features[4],
            'MFCC_6': mfcc_features[5],
            'MFCC_7': mfcc_features[6],
            'MFCC_8': mfcc_features[7],
            'MFCC_9': mfcc_features[8],
            'MFCC_10': mfcc_features[9],
            'MFCC_11': mfcc_features[10],
            'MFCC_12': mfcc_features[11],
            'MFCC_13': mfcc_features[12],
            'Gender_Enc': gender_enc,
            'Allergies_Enc': allergies_enc,
            'Cry_Type_Enc': cry_type_enc,
            'Cry_Reason_Enc': cry_reason_enc,
            'Age_Group_Enc': age_group_enc,
            'IsNight': is_night,
            'IsWeekend': is_weekend,
            'Is_Fever': is_fever,
            'Is_High_Fever': is_high_fever,
            'Is_Tachycardia': is_tachycardia,
            'Is_Tachypnea': is_tachypnea,
            'Is_Low_Oxygen': is_low_oxygen
        }
        
        # التأكد من وجود جميع الميزات المطلوبة
        feature_vector = []
        for feature in self.feature_names:
            if feature not in feature_dict:
                raise ValueError(f"الميزة '{feature}' مفقودة من البيانات المدخلة")
            feature_vector.append(feature_dict[feature])
        
        # إرجاع DataFrame بنفس أسماء الميزات المستخدمة أثناء التدريب
        return pd.DataFrame([feature_vector], columns=self.feature_names)
    
    def analyze_history(self, infant_id: str, current_cry_type: str) -> Dict:
        """تحليل تاريخ الطفل لتقديم توصيات مخصصة"""
        history = self.infant_history[infant_id][-10:]  # آخر 10 أحداث
        
        analysis = {
            'pattern_detected': False,
            'repeated_issue': None,
            'time_since_last_similar': None,
            'frequency_last_24h': 0
        }
        
        if len(history) > 2:
            # التحقق من تكرار نفس المشكلة
            similar_events = [h for h in history if h.get('cry_type') == current_cry_type]
            if len(similar_events) >= 3:
                analysis['pattern_detected'] = True
                analysis['repeated_issue'] = current_cry_type
                
                # حساب الوقت منذ آخر حدث مشابه
                last_similar = similar_events[-1].get('timestamp')
                if last_similar:
                    time_diff = datetime.now() - last_similar
                    analysis['time_since_last_similar'] = time_diff.total_seconds() / 3600
            
            # حساب التكرار خلال 24 ساعة
            last_24h = [h for h in history if (datetime.now() - h.get('timestamp', datetime.now())).total_seconds() < 86400]
            analysis['frequency_last_24h'] = len(last_24h)
        
        return analysis
    
    def get_personalized_recommendation(self, 
                                        infant_id: str,
                                        infant_name: str = "طفلي",
                                        **kwargs) -> Dict:
        """
        الحصول على توصية مخصصة للطفل
        
        المعاملات المطلوبة:
        - infant_id: معرف الطفل
        - infant_name: اسم الطفل
        - Age_Months, Weight_Kg, Temperature_C, Heart_Rate_BPM, Breathing_Rate,
          Oxygen_Level, Cry_Type, Last_Feed_Hours, Last_Sleep_Hours, Last_Diaper_Hours, إلخ
        """
        
        # تحليل التاريخ
        cry_type = kwargs.get('Cry_Type', 'Hunger')
        history_analysis = self.analyze_history(infant_id, cry_type)
        
        # استخراج الميزات
        features_df = self.extract_features(kwargs)
        
        # تطبيع الميزات باستخدام الـ scaler المحفوظ
        # ========================================
# تطبيق الـ Scaling فقط على الميزات الرقمية
# ========================================

        numeric_features = [
    'Age_Months',
    'Weight_Kg',
    'Height_Cm',
    'Temperature_C',
    'Heart_Rate_BPM',
    'Breathing_Rate',
    'Oxygen_Level',
    'Movement_Level',
    'Sleep_Duration_Hours',
    'Last_Feed_Hours',
    'Last_Sleep_Hours',
    'Last_Diaper_Hours',
    'Cry_Intensity',
    'Temp_Heart_Ratio',
    'Temp_Breathing_Ratio',
    'Cry_Intensity_Temp',
    'Cry_Intensity_Heart',
    'Feed_Sleep_Interaction',
    'Feed_Diaper_Interaction',
    'Hour',
    'Risk_Score'
]

# إضافة MFCC
        numeric_features.extend([f'MFCC_{i}' for i in range(1, 14)])

# نسخ البيانات
        features_processed = features_df.copy()

# Scaling فقط للميزات الرقمية
        features_processed[numeric_features] = self.scaler.transform(
    features_processed[numeric_features]
)

# تحويل إلى numpy array للنموذج
        features_scaled = features_processed
        
        # التنبؤ
        prediction = self.model.predict(features_scaled)
        prediction_proba = self.model.predict_proba(features_scaled)
        
        # prediction الحقيقي من النموذج
        predicted_encoded = int(prediction[0])

# اسم الفئة الحقيقي
        priority_name = self.rec_encoder.inverse_transform([predicted_encoded])[0]

# ربط الاسم بالرقم الصحيح
        priority_mapping = {
    'روتيني': 0,
    'انتباه': 1,
    'عاجل': 2,
    'طارئ': 3,
    'حالة طوارئ قصوى': 4
}

        predicted_class = priority_mapping.get(priority_name, 0)

        confidence = float(np.max(prediction_proba))
        
        # ========================================
        # بناء التوصية المخصصة
        # ========================================
        
        # تحديد السبب الرئيسي
        reason = self._determine_reason(kwargs, cry_type)
        
        # تحديد الإجراء
        action = self._determine_action(kwargs, predicted_class, reason)
        
        # نصائح إضافية بناءً على التاريخ
        custom_advice = ""
        if history_analysis['pattern_detected']:
            custom_advice = f" لاحظت أن {infant_name} يعاني من {reason} بشكل متكرر. "
            if history_analysis['frequency_last_24h'] > 5:
                custom_advice += "قد يكون من الجيد استشارة الطبيب لتقييم الحالة."
            else:
                custom_advice += "راقب الأعراض وحاول تغيير روتين اليوم."
        
        # إضافة نصائح خاصة بالعمر
        age = kwargs.get('Age_Months', 6)
        if age < 3:
            custom_advice += " تذكير: الأطفال في هذا العمر يحتاجون رضاعة كل 2-3 ساعات."
        elif age < 6:
            custom_advice += " قد يكون الطفل في مرحلة التسنين المبكرة."
        
        # إضافة نصائح للولادة المبكرة
        if kwargs.get('Premature', 0) == 1:
            custom_advice += " (ملاحظة: الطفل مولود مبكر - استشر الطبيب عند أي علامة مرضية)"
        
        # بناء النص النهائي
        template = self.recommendation_templates.get(predicted_class, self.recommendation_templates[0])
        recommendation_text = template['ar'].format(
            baby_name=infant_name,
            reason=reason,
            action=action,
            custom_advice=custom_advice
        )
        
        # إضافة ملخص العلامات الحيوية
        vitals_summary = self._generate_vitals_summary(kwargs)
        recommendation_text += f"\n\n📊 {vitals_summary}"
        
        # ========================================
        # تخزين الحدث في التاريخ
        # ========================================
        self.infant_history[infant_id].append({
            'timestamp': datetime.now(),
            'cry_type': cry_type,
            'predicted_class': predicted_class,
            'confidence': confidence,
            'vitals': {
                'temp': kwargs.get('Temperature_C'),
                'heart_rate': kwargs.get('Heart_Rate_BPM'),
                'breathing': kwargs.get('Breathing_Rate')
            }
        })
        
        # الحفاظ على آخر 20 حدث فقط
        if len(self.infant_history[infant_id]) > 20:
            self.infant_history[infant_id] = self.infant_history[infant_id][-20:]
        
        return {
            'infant_id': infant_id,
            'infant_name': infant_name,
            'recommendation': recommendation_text,
            'priority_level': predicted_class,
            'priority_name': priority_name,
            'confidence': confidence,
            'reason': reason,
            'action': action,
            'vitals_summary': vitals_summary,
            'history_analysis': history_analysis,
            'timestamp': datetime.now().isoformat()
        }
    
    def _determine_reason(self, data: Dict, cry_type: str) -> str:
        """تحديد سبب التوصية"""
        temp = data.get('Temperature_C', 37)
        
        if temp >= 39.0:
            return self.reason_mapping['high_fever']
        elif temp >= 38.0:
            return self.reason_mapping['fever']
        
        breathing = data.get('Breathing_Rate', 40)
        if breathing > 65:
            return self.reason_mapping['breathing']
        
        heart = data.get('Heart_Rate_BPM', 130)
        if heart > 170:
            return self.reason_mapping['heart_rate']
        
        if cry_type == 'Hunger':
            return self.reason_mapping['hunger']
        elif cry_type == 'Sleepiness':
            return self.reason_mapping['sleep']
        elif cry_type == 'Colic':
            return self.reason_mapping['colic']
        elif cry_type == 'Pain':
            return self.reason_mapping['pain']
        elif cry_type == 'Discomfort':
            return self.reason_mapping['diaper']
        
        return 'احتياجات روتينية'
    
    def _determine_action(self, data: Dict, priority: int, reason: str) -> str:
        """تحديد الإجراء المناسب حسب الأولوية والسبب"""
        temp = data.get('Temperature_C', 37)
        
        if priority >= 3:
            if temp >= 39.0:
                return "اتصل بالإسعاف أو توجه لأقرب مستشفى فوراً"
            return self.action_mapping.get('high_fever', 'استشر الطبيب فوراً')
        
        # محاولة مطابقة السبب مع مفاتيح action_mapping
        reverse_mapping = {
            'ارتفاع درجة الحرارة': 'fever',
            'حرارة عالية جداً': 'high_fever',
            'الجوع': 'hunger',
            'النعاس والتعب': 'sleep',
            'المغص': 'colic',
            'ألم': 'pain',
            'صعوبة في التنفس': 'breathing',
            'اضطراب في نبضات القلب': 'heart_rate',
            'حفاض مبلل أو متسخ': 'diaper'
        }
        
        reason_key = reverse_mapping.get(reason)
        if reason_key and reason_key in self.action_mapping:
            return self.action_mapping[reason_key]
        
        return "راقب حالة الطفل وقدم الراحة اللازمة"
    
    def _generate_vitals_summary(self, data: Dict) -> str:
        """إنشاء ملخص للعلامات الحيوية"""
        temp = data.get('Temperature_C')
        heart = data.get('Heart_Rate_BPM')
        breathing = data.get('Breathing_Rate')
        oxygen = data.get('Oxygen_Level')
        
        summary = f"درجة الحرارة: {temp}°C | "
        summary += f"النبض: {heart} BPM | "
        summary += f"التنفس: {breathing}/دقيقة | "
        summary += f"الأكسجين: {oxygen}%"
        
        # إشارات تحذيرية
        warnings = []
        if temp and temp >= 38.0:
            warnings.append("⚠️ حرارة مرتفعة")
        if heart and heart > 160:
            warnings.append("⚠️ نبض سريع")
        if breathing and breathing > 60:
            warnings.append("⚠️ تنفس سريع")
        if oxygen and oxygen < 94:
            warnings.append("⚠️ أكسجين منخفض")
        
        if warnings:
            summary += f"\n🔴 تنبيهات: {', '.join(warnings)}"
        
        return summary


# مثال على الاستخدام
if __name__ == "__main__":
    # تهيئة المحرك
    recommender = PersonalizedRecommender()
    
    # بيانات عينة لطفل (يجب أن تحتوي على جميع الحقول الأساسية)
    sample_data = {
        'Age_Months': 4,
        'Weight_Kg': 6.2,
        'Height_Cm': 62,
        'Temperature_C': 38.2,
        'Heart_Rate_BPM': 148,
        'Breathing_Rate': 52,
        'Oxygen_Level': 96,
        'Movement_Level': 0.6,
        'Sleep_Duration_Hours': 0.2,
        'Last_Feed_Hours': 3.2,
        'Last_Sleep_Hours': 2.5,
        'Last_Diaper_Hours': 1.8,
        'Cry_Intensity': 0.85,
        'Cry_Type': 'Hunger',
        'Cry_Reason': 'overdue_feeding',
        'Gender': 'Male',
        'Allergies': 'None',
        'Premature': 0,
        'Hour': 14,
        'IsWeekend': 0
    }
    
    # الحصول على توصية
    result = recommender.get_personalized_recommendation(
        infant_id='TEST_001',
        infant_name='يوسف',
        **sample_data
    )
    
    print("\n" + "="*60)
    print("توصية مخصصة للطفل:")
    print("="*60)
    print(f"👶 الطفل: {result['infant_name']}")
    print(f"📊 مستوى الأولوية: {result['priority_name']}")
    print(f"🎯 نسبة الثقة: {result['confidence']:.2%}")
    print(f"\n💡 {result['recommendation']}")
    print("="*60)