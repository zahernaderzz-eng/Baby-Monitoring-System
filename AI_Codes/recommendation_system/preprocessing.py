# preprocessing.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
import joblib

def load_and_preprocess(file_path='infant_care_dataset.csv'):
    """تحميل وتجهيز البيانات"""
    print("📂 تحميل البيانات...")
    df = pd.read_csv(file_path, parse_dates=['Timestamp'])
    print(f"✅ تم تحميل {len(df):,} سجل")
    
    # ========================================
    # 1. إنشاء ميزات جديدة (Feature Engineering)
    # ========================================
    print("🔧 إنشاء ميزات جديدة...")
    
    # ميزات الوقت
    df['Hour'] = pd.to_datetime(df['Timestamp']).dt.hour
    df['IsNight'] = ((df['Hour'] >= 22) | (df['Hour'] <= 5)).astype(int)
    df['IsWeekend'] = (pd.to_datetime(df['Timestamp']).dt.dayofweek >= 5).astype(int)
    
    # ميزات تفاعلية
    df['Temp_Heart_Ratio'] = df['Temperature_C'] / df['Heart_Rate_BPM']
    df['Temp_Breathing_Ratio'] = df['Temperature_C'] / df['Breathing_Rate']
    df['Cry_Intensity_Temp'] = df['Cry_Intensity'] * df['Temperature_C']
    df['Cry_Intensity_Heart'] = df['Cry_Intensity'] * df['Heart_Rate_BPM']
    df['Feed_Sleep_Interaction'] = df['Last_Feed_Hours'] * df['Last_Sleep_Hours']
    df['Feed_Diaper_Interaction'] = df['Last_Feed_Hours'] * df['Last_Diaper_Hours']
    
    # ميزات العمر
    df['Age_Group'] = pd.cut(df['Age_Months'], bins=[0, 3, 6, 12, 24], labels=['0-3m', '3-6m', '6-12m', '12-24m'])
    
    # مؤشرات خطر
    df['Is_Fever'] = (df['Temperature_C'] >= 38.0).astype(int)
    df['Is_High_Fever'] = (df['Temperature_C'] >= 39.0).astype(int)
    df['Is_Tachycardia'] = (df['Heart_Rate_BPM'] > 160).astype(int)
    df['Is_Tachypnea'] = (df['Breathing_Rate'] > 60).astype(int)
    df['Is_Low_Oxygen'] = (df['Oxygen_Level'] < 94).astype(int)
    
    # درجة الخطورة الكلية
    df['Risk_Score'] = (
        df['Is_High_Fever'] * 4 +
        df['Is_Tachycardia'] * 2 +
        df['Is_Tachypnea'] * 2 +
        df['Is_Low_Oxygen'] * 3 +
        (df['Priority'] >= 3).astype(int) * 2
    )
    
    # ========================================
    # 2. معالجة المتغيرات الفئوية
    # ========================================
    print("🏷️ ترميز المتغيرات الفئوية...")
    
    le_dict = {}
    
    categorical_cols = ['Gender', 'Allergies', 'Cry_Type', 'Cry_Reason', 'Recommendation_Category', 'Age_Group']
    for col in categorical_cols:
        le = LabelEncoder()
        df[f'{col}_Enc'] = le.fit_transform(df[col].astype(str))
        le_dict[col] = le
        print(f"   - {col}: {len(le.classes_)} فئة")
    
    # ========================================
    # 3. تطبيع الميزات العددية
    # ========================================
    print("📏 تطبيع الميزات العددية...")
    
    numeric_features = [
        'Age_Months', 'Weight_Kg', 'Height_Cm', 'Temperature_C', 'Heart_Rate_BPM',
        'Breathing_Rate', 'Oxygen_Level', 'Movement_Level', 'Sleep_Duration_Hours',
        'Last_Feed_Hours', 'Last_Sleep_Hours', 'Last_Diaper_Hours', 'Cry_Intensity',
        'Temp_Heart_Ratio', 'Temp_Breathing_Ratio', 'Cry_Intensity_Temp',
        'Cry_Intensity_Heart', 'Feed_Sleep_Interaction', 'Feed_Diaper_Interaction',
        'Hour', 'Risk_Score'
    ]
    
    # إضافة ميزات MFCC
    mfcc_cols = [f'MFCC_{i}' for i in range(1, 14)]
    numeric_features.extend(mfcc_cols)
    
    # استخدام RobustScaler (أفضل للبيانات التي تحتوي على قيم شاذة)
    scaler = RobustScaler()
    df[numeric_features] = scaler.fit_transform(df[numeric_features])
    
    # ========================================
    # 4. تجهيز الـ Target
    # ========================================
    # تحويل Priority إلى فئات للتوصية
    priority_to_rec = {
        0: 'روتيني',
        1: 'انتباه',
        2: 'عاجل',
        3: 'طارئ',
        4: 'حالة طوارئ قصوى'
    }
    df['Rec_Level'] = df['Priority'].map(priority_to_rec)
    
    le_rec = LabelEncoder()
    df['Rec_Level_Enc'] = le_rec.fit_transform(df['Rec_Level'])
    
    # ========================================
    # 5. اختيار الميزات النهائية
    # ========================================
    features_to_keep = numeric_features + [
        'Gender_Enc', 'Allergies_Enc', 'Cry_Type_Enc', 'Cry_Reason_Enc',
        'Age_Group_Enc', 'IsNight', 'IsWeekend', 'Is_Fever', 'Is_High_Fever',
        'Is_Tachycardia', 'Is_Tachypnea', 'Is_Low_Oxygen'
    ]
    
    # إضافة Recommendation_Category_Enc للـ target (اختياري)
    target_col = 'Rec_Level_Enc'
    
    # إزالة الصفوف التي تحتوي على قيم مفقودة
    df_clean = df[features_to_keep + [target_col]].dropna()
    
    print(f"\n✅ بعد المعالجة: {len(df_clean):,} سجل")
    print(f"📊 عدد الميزات: {len(features_to_keep)}")
    
    # حفظ الأدوات
    joblib.dump(scaler, 'scaler.pkl')
    joblib.dump(le_dict, 'label_encoders.pkl')
    joblib.dump(le_rec, 'rec_level_encoder.pkl')
    
    return df_clean, features_to_keep, target_col, scaler, le_dict, le_rec

def create_train_test_data(df, features, target, use_smote=True):
    """تقسيم البيانات وتطبيق SMOTE للتعامل مع عدم التوازن"""
    X = df[features]
    y = df[target]
    
    # تقسيم البيانات
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n📊 حجم بيانات التدريب: {len(X_train):,}")
    print(f"📊 حجم بيانات الاختبار: {len(X_test):,}")
    print(f"📊 توزيع الفئات في التدريب:\n{y_train.value_counts()}")
    
    # SMOTE لتحسين التعامل مع الفئات غير المتوازنة
    if use_smote:
        print("\n🔄 تطبيق SMOTE لموازنة البيانات...")
        smote = SMOTE(random_state=42, k_neighbors=3)
        X_train, y_train = smote.fit_resample(X_train, y_train)
        print(f"✅ بعد SMOTE: {len(X_train):,} سجل")
        print(f"توزيع الفئات بعد SMOTE:\n{y_train.value_counts()}")
    
    return X_train, X_test, y_train, y_test

if __name__ == "__main__":
    df_clean, features, target, scaler, le_dict, le_rec = load_and_preprocess()
    X_train, X_test, y_train, y_test = create_train_test_data(df_clean, features, target)
    
    # حفظ البيانات المعالجة
    joblib.dump(X_train, 'X_train.pkl')
    joblib.dump(X_test, 'X_test.pkl')
    joblib.dump(y_train, 'y_train.pkl')
    joblib.dump(y_test, 'y_test.pkl')

    # حفظ أسماء الميزات
    joblib.dump(features, 'feature_names.pkl')
    print("\n💾 تم حفظ البيانات المعالجة")