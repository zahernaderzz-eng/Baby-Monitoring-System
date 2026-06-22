# recommendation_model.py
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

def train_lightgbm_model(X_train, y_train, X_test, y_test):
    """تدريب نموذج LightGBM المحسن"""
    print("🚀 تدريب نموذج LightGBM...")
    
    # حساب أوزان الفئات لمعالجة عدم التوازن
    unique, counts = np.unique(y_train, return_counts=True)
    class_weights = {i: 1.0 / (counts[i] / len(y_train)) for i in unique}
    
    params = {
        'objective': 'multiclass',
        'num_class': len(unique),
        'metric': 'multi_logloss',
        'boosting_type': 'gbdt',
        'num_leaves': 65,
        'learning_rate': 0.03,
        'feature_fraction': 0.75,
        'bagging_fraction': 0.75,
        'bagging_freq': 5,
        'min_child_samples': 20,
        'reg_alpha': 0.1,
        'reg_lambda': 0.1,
        'verbosity': -1,
        'seed': 42,
        'class_weight': 'balanced'
    }
    
    train_data = lgb.Dataset(X_train, label=y_train)
    valid_data = lgb.Dataset(X_test, label=y_test, reference=train_data)
    
    # تدريب مع early stopping
    model = lgb.train(
        params,
        train_data,
        valid_sets=[valid_data],
        num_boost_round=500,
        callbacks=[
            lgb.early_stopping(30),
            lgb.log_evaluation(50)
        ]
    )
    
    # التنبؤ
    y_pred_proba = model.predict(X_test)
    y_pred = np.argmax(y_pred_proba, axis=1)
    
    # التقييم
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print(f"✅ LightGBM - الدقة: {accuracy:.4f}, F1-Score: {f1:.4f}")
    
    return model, y_pred, y_pred_proba

def train_xgboost_model(X_train, y_train, X_test, y_test):
    """تدريب نموذج XGBoost"""
    print("🚀 تدريب نموذج XGBoost...")
    
    unique, counts = np.unique(y_train, return_counts=True)
    
    model = xgb.XGBClassifier(
        n_estimators=300,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective='multi:softprob',
        num_class=len(unique),
        random_state=42,
        eval_metric='mlogloss',
        use_label_encoder=False
    )
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False
    )
    
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print(f"✅ XGBoost - الدقة: {accuracy:.4f}, F1-Score: {f1:.4f}")
    
    return model, y_pred, y_pred_proba

def train_ensemble_model(X_train, y_train, X_test, y_test):
    """تدريب نموذج Ensemble يجمع بين عدة خوارزميات"""
    print("🚀 تدريب نموذج Ensemble...")
    
    unique, counts = np.unique(y_train, return_counts=True)
    num_classes = len(unique)
    
    # نماذج فردية
    lgb_model = lgb.LGBMClassifier(
        n_estimators=200,
        num_leaves=55,
        learning_rate=0.05,
        class_weight='balanced',
        random_state=42,
        verbose=-1
    )
    
    xgb_model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=7,
        learning_rate=0.05,
        random_state=42,
        use_label_encoder=False,
        eval_metric='mlogloss'
    )
    
    rf_model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        class_weight='balanced'
    )
    
    # Voting Classifier
    ensemble = VotingClassifier(
        estimators=[
            ('lgb', lgb_model),
            ('xgb', xgb_model),
            ('rf', rf_model)
        ],
        voting='soft',
        weights=[2, 1, 1]  # إعطاء وزن أكبر لـ LightGBM
    )
    
    ensemble.fit(X_train, y_train)
    
    y_pred = ensemble.predict(X_test)
    y_pred_proba = ensemble.predict_proba(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print(f"✅ Ensemble - الدقة: {accuracy:.4f}, F1-Score: {f1:.4f}")
    
    return ensemble, y_pred, y_pred_proba

def plot_confusion_matrix(y_true, y_pred, class_names, title="Confusion Matrix"):
    """رسم مصفوفة الارتباك"""
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=class_names, yticklabels=class_names)
    plt.title(title, fontsize=14)
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.tight_layout()
    plt.savefig('confusion_matrix.png', dpi=150)
    plt.show()

def plot_feature_importance(model, feature_names, top_n=20):
    """رسم أهمية الميزات"""
    if hasattr(model, 'feature_importances_'):
        importance = model.feature_importances_
    elif hasattr(model, 'named_estimators_'):
        # للـ ensemble
        importance = model.named_estimators_['lgb'].feature_importances_
    else:
        print("لا يمكن استخراج أهمية الميزات")
        return
    
    importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': importance
    }).sort_values('importance', ascending=False).head(top_n)
    
    plt.figure(figsize=(12, 8))
    sns.barplot(data=importance_df, x='importance', y='feature')
    plt.title(f'Top {top_n} Most Important Features', fontsize=14)
    plt.xlabel('Importance', fontsize=12)
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=150)
    plt.show()
    
    return importance_df

if __name__ == "__main__":
    # تحميل البيانات
    X_train = joblib.load('X_train.pkl')
    X_test = joblib.load('X_test.pkl')
    y_train = joblib.load('y_train.pkl')
    y_test = joblib.load('y_test.pkl')

    feature_names = joblib.load('feature_names.pkl')
    
    # تحميل أسماء الميزات
    df_clean = pd.read_csv('infant_care_dataset.csv', nrows=0)
    # (ملاحظة: تحتاج لتحميل الميزات من preprocessing)
    
    # تدريب النماذج
    print("="*60)
    print("بدء تدريب نماذج التوصية")
    print("="*60)
    
    # LightGBM
    lgb_model, lgb_pred, lgb_proba = train_lightgbm_model(X_train, y_train, X_test, y_test)
    
    # XGBoost
    xgb_model, xgb_pred, xgb_proba = train_xgboost_model(X_train, y_train, X_test, y_test)
    
    # Ensemble
    ensemble_model, ensemble_pred, ensemble_proba = train_ensemble_model(X_train, y_train, X_test, y_test)
    
    # طباعة التقرير الكامل لأفضل نموذج
    print("\n" + "="*60)
    print("تقرير أفضل نموذج (Ensemble)")
    print("="*60)
    
    # أسماء الفئات (تحتاج للتعديل حسب بياناتك)
    class_names = ['روتيني', 'انتباه', 'عاجل', 'طارئ', 'حالة طوارئ قصوى']
    
    print(classification_report(y_test, ensemble_pred, target_names=class_names))
    
    # رسم المصفوفة
    plot_confusion_matrix(y_test, ensemble_pred, class_names, "Recommendation System - Confusion Matrix")
    
    # حفظ أفضل نموذج
    joblib.dump(ensemble_model, 'recommendation_model.pkl')
    print("\n💾 تم حفظ النموذج في 'recommendation_model.pkl'")