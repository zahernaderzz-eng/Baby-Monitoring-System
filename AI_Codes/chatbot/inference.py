import json
import torch
import numpy as np
import pickle
import re
import traceback
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from utils import tokenize, load_vocab
from intent_model import IntentClassifier
from rag_model import Encoder, Decoder, Seq2Seq

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"🖥️ Using device: {device}")

# ------------------- تحميل المفردات -------------------
try:
    vocab = load_vocab()
    print(f"✅ Vocab size: {len(vocab)}")
except:
    vocab = {"<PAD>":0, "<UNK>":1, "<SOS>":2, "<EOS>":3}

# ------------------- تحميل embeddings -------------------
try:
    embedding_matrix = np.load("models/fasttext/embedding_matrix.npy")
    pretrained_embeddings = torch.tensor(embedding_matrix, dtype=torch.float32)
except:
    pretrained_embeddings = None

# ------------------- تحميل intent model -------------------
try:
    with open("models/intent2idx.json", "r") as f:
        intent2idx = json.load(f)
    idx2intent = {v:k for k,v in intent2idx.items()}
    intent_model = IntentClassifier(len(vocab), 100, 128, len(intent2idx), pretrained_embeddings)
    intent_model.load_state_dict(torch.load("models/intent_classifier.pt", map_location=device))
    intent_model.to(device).eval()
    print("✅ Intent model loaded")
except Exception as e:
    print(f"⚠️ Intent model not loaded: {e}")
    intent_model = None

# ------------------- تحميل retrieval data -------------------
try:
    with open("models/retrieval/metadata.pkl", "rb") as f:
        meta = pickle.load(f)
    data = meta["data"]
    questions = meta["questions"]
    with open("models/retrieval/tfidf_vectorizer.pkl", "rb") as f:
        tfidf_vectorizer = pickle.load(f)
    with open("models/retrieval/tfidf_matrix.pkl", "rb") as f:
        tfidf_matrix = pickle.load(f)
    embeddings_ret = np.load("models/retrieval/embeddings.npy")
    embeddings_ret = normalize(embeddings_ret)
    print(f"✅ Retrieval data loaded: {len(data)} items")
except Exception as e:
    print(f"❌ Retrieval data not loaded: {e}")
    data = []
    tfidf_vectorizer = None

# ------------------- تحميل المولدات (Seq2Seq) -------------------
generators = {}
for lang in ["en", "ar"]:
    try:
        model_path = f"models/generator_{lang}.pt"
        encoder = Encoder(len(vocab), 100, 256, pretrained_embeddings)
        decoder = Decoder(len(vocab), 100, 256, pretrained_embeddings)
        seq2seq = Seq2Seq(encoder, decoder, device)
        seq2seq.load_state_dict(torch.load(model_path, map_location=device))
        seq2seq.to(device).eval()
        generators[lang] = seq2seq
        print(f"✅ Generator for {lang} loaded")
    except Exception as e:
        print(f"⚠️ Generator for {lang} not loaded: {e}")
        generators[lang] = None

# ------------------- دوال مساعدة -------------------
def generate_answer(question, language, max_len=50):
    """توليد إجابة باستخدام Seq2Seq"""
    gen = generators.get(language)
    if gen is None:
        return "", 0.0
    try:
        tokens = tokenize(question)[:30]
        indices = [vocab["<SOS>"]] + [vocab.get(t, vocab["<UNK>"]) for t in tokens] + [vocab["<EOS>"]]
        indices = indices[:30] + [vocab["<PAD>"]] * (30 - len(indices))
        src = torch.tensor([indices]).to(device)
        with torch.no_grad():
            encoder_outputs, hidden, cell = gen.encoder(src)
            input_token = torch.tensor([vocab["<SOS>"]]).to(device)
            generated_ids = []
            for _ in range(max_len):
                output, hidden, cell = gen.decoder(input_token, hidden, cell, encoder_outputs)
                next_token = output.argmax(1).item()
                if next_token == vocab["<EOS>"]:
                    break
                generated_ids.append(next_token)
                input_token = torch.tensor([next_token]).to(device)
        inv_vocab = {v:k for k,v in vocab.items()}
        answer = " ".join([inv_vocab.get(idx, "<UNK>") for idx in generated_ids])
        return answer, 1.0
    except Exception as e:
        print(f"Generation error: {e}")
        return "", 0.0

def compute_question_similarity(q1, q2):
    """حساب التشابه بين سؤالين باستخدام TF-IDF"""
    if not tfidf_vectorizer:
        return 0.0
    try:
        vecs = tfidf_vectorizer.transform([q1, q2])
        sim = cosine_similarity(vecs[0:1], vecs[1:2])[0][0]
        return sim
    except:
        return 0.0

def retrieve_similar(question, language, age_months=None, top_k=3, exclude_answers=None):
    """
    استرجاع مع تصفية بالعمر واستبعاد قائمة من الإجابات.
    exclude_answers: list of strings (نصوص الإجابات التي نريد تجنبها)
    """
    if not data or tfidf_vectorizer is None:
        return []
    if exclude_answers is None:
        exclude_answers = []
    
    # تصفية حسب اللغة والعمر
    filtered = []
    for i, item in enumerate(data):
        if item["language"] != language:
            continue
        if age_months is not None and "avg_age" in item:
            if abs(item["avg_age"] - age_months) > 3:
                continue
        filtered.append(i)
    if not filtered:
        return []
    
    sub_data = [data[i] for i in filtered]
    sub_tfidf = tfidf_matrix[filtered]
    sub_emb = embeddings_ret[filtered]

    q_vec = tfidf_vectorizer.transform([question])
    tfidf_sim = cosine_similarity(q_vec, sub_tfidf).flatten()

    # Embedding similarity
    q_tokens = tokenize(question)
    q_vecs = []
    for t in q_tokens:
        idx = vocab.get(t, vocab["<UNK>"])
        if idx < pretrained_embeddings.shape[0]:
            q_vecs.append(pretrained_embeddings[idx].cpu().numpy())
    if q_vecs:
        q_emb = np.mean(q_vecs, axis=0).reshape(1, -1)
        q_emb = normalize(q_emb)
        emb_sim = cosine_similarity(q_emb, sub_emb).flatten()
    else:
        emb_sim = np.zeros(len(sub_data))

    combined = 0.6 * tfidf_sim + 0.4 * emb_sim
    
    # ترتيب النتائج تنازلياً
    sorted_indices = np.argsort(combined)[::-1]
    results = []
    for idx in sorted_indices:
        if len(results) >= top_k:
            break
        answer_text = sub_data[idx]["answer"]
        # استبعاد إذا كانت الإجابة في القائمة السوداء
        if answer_text in exclude_answers:
            continue
        results.append(sub_data[idx])
    
    # إذا لم نجد أي نتيجة بعد الاستبعاد، نأخذ أول نتيجة (حتى لو كانت مكررة)
    if not results and sorted_indices.size > 0:
        results.append(sub_data[sorted_indices[0]])
    return results

def chat(question, age_months=None, language="en", memory=None):
    """
    memory: قائمة تحتوي على آخر المحادثات، كل عنصر: {"question": str, "answer": str}
    """
    print(f"\n📨 Chat: lang={language}, age={age_months}, q={question[:100]}")
    
    # استخراج آخر 3 إجابات من الذاكرة (لمنع التكرار)
    exclude_answers = []
    if memory and len(memory) > 0:
        # نأخذ آخر 3 إجابات مختلفة (قد تكون متكررة)
        for entry in reversed(memory[-3:]):
            if entry.get("answer") and entry["answer"] not in exclude_answers:
                exclude_answers.append(entry["answer"])
    print(f"🚫 Excluding {len(exclude_answers)} previous answers")
    
    # بناء سياق من آخر سؤالين فقط
    contextual_query = question
    if memory and len(memory) > 0:
        last_q = memory[-1].get("question")
        if last_q and last_q != question:
            # إذا كان السؤال الجديد مختلفاً تماماً (تشابه منخفض) لا نضيف سياق
            sim = compute_question_similarity(question, last_q)
            if sim > 0.3:
                contextual_query = last_q + " " + question
                print(f"🔗 Using context (sim={sim:.2f}): {contextual_query[:80]}")
            else:
                print(f"⏭️ Skipping context (low sim={sim:.2f})")

    # التنبؤ بالنية (اختياري)
    intent = None
    if intent_model:
        try:
            tokens = tokenize(contextual_query)[:50]
            indices = [vocab.get(t, vocab["<UNK>"]) for t in tokens]
            indices += [vocab["<PAD>"]] * (50 - len(indices))
            inp = torch.tensor([indices]).to(device)
            with torch.no_grad():
                probs = torch.softmax(intent_model(inp), dim=1)
                conf, pred = torch.max(probs, dim=1)
                if conf > 0.6:
                    intent = list(intent2idx.keys())[pred.item()]
            print(f"🎯 Intent: {intent} (conf={conf:.2f})")
        except:
            pass

    # الاسترجاع مع استبعاد الإجابات السابقة
    retrieved = retrieve_similar(contextual_query, language, age_months, top_k=3, exclude_answers=exclude_answers)
    best_retrieved = retrieved[0] if retrieved else None
    retrieved_answer = best_retrieved["answer"] if best_retrieved else ""
    if age_months and "{age}" in retrieved_answer:
        retrieved_answer = retrieved_answer.replace("{age}", str(age_months))

    # التحقق من تكرار الإجابة حتى بعد الاستبعاد (قد يحدث إذا كانت القائمة السوداء غير كافية)
    # نقارن التشابه بين السؤال الحالي والسؤال السابق، فإذا كان السؤال مختلفاً لكن الإجابة هي نفسها نرفضها
    force_generate = False
    if memory and len(memory) > 0 and retrieved_answer:
        last_answer = memory[-1].get("answer")
        last_question = memory[-1].get("question")
        if last_answer and retrieved_answer == last_answer:
            # هل السؤال الحالي مختلف بشكل كبير عن السؤال السابق؟
            if last_question:
                sim_q = compute_question_similarity(question, last_question)
                if sim_q < 0.5:  # سؤال مختلف
                    force_generate = True
                    print(f"⚠️ Different question (sim={sim_q:.2f}) but same answer -> forcing generation")

    # التوليد
    generated_answer, gen_conf = generate_answer(question, language)

    # استراتيجية RAG المتقدمة مع منع التكرار القسري
    final_answer = ""
    if force_generate and generated_answer and len(generated_answer) > 10:
        final_answer = generated_answer
        print("✨ Using generated answer due to repetition avoidance")
    elif retrieved_answer and len(retrieved_answer) > 20:
        final_answer = retrieved_answer
    elif generated_answer and len(generated_answer) > 10:
        final_answer = generated_answer
    else:
        # محاولة الحصول على ثاني أفضل نتيجة (بدون استبعاد)
        fallback_retrieved = retrieve_similar(contextual_query, language, age_months, top_k=1, exclude_answers=[])
        if fallback_retrieved:
            final_answer = fallback_retrieved[0]["answer"]
            if age_months and "{age}" in final_answer:
                final_answer = final_answer.replace("{age}", str(age_months))
        else:
            fallback_ar = "عذراً، لم أستطع إيجاد إجابة دقيقة. يرجى استشارة طبيب أطفال."
            fallback_en = "Sorry, I couldn't find an accurate answer. Please consult a pediatrician."
            final_answer = fallback_ar if language == "ar" else fallback_en

    print(f"✅ Final answer: {final_answer[:200]}")
    return final_answer