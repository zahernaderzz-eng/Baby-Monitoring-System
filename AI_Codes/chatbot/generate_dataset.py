import json
import random
import re

# ============================================================================
# TEMPLATES الكاملة (تم دمج جميع الأقسام المطلوبة)
# ============================================================================

templates = {
    "feeding": {
        "ar": {
            "question": [
                "كم مرة يجب إرضاع الطفل في عمر {age} شهر؟",
                "ما هي كمية الحليب المناسبة لعمر {age} شهر؟",
                "متى أبدأ بإدخال الأطعمة الصلبة للطفل في عمر {age} شهر؟",
                "ما هي أفضل الأطعمة لعمر {age} شهر؟",
                "هل يمكن إعطاء الماء للطفل في عمر {age} شهر؟",
                "كم وجبة يحتاج الطفل في عمر {age} شهر؟",
                "هل يحتاج طفلي البالغ من العمر {age} شهراً إلى فيتامينات؟",
                "ما هي علامات الجوع عند الرضيع في عمر {age} شهر؟",
                "هل يرفض طفلي الأكل في عمر {age} شهر؟",
                "ماذا أفعل إذا كان طفلي لا يأكل جيداً؟",
                "هل طبيعي أن يقل أكل الطفل فجأة؟",
                "ما هي أطعمة يجب تجنبها للرضع؟",
                "هل يمكن إعطاء العسل للطفل؟"
            ],
            "colloquial": [
                "البيبي بتاعي عنده {age} شهر ياكل كام مرة في اليوم؟",
                "عندي طفل {age} شهر، أعطيه كام مل لبن؟",
                "امتى أبدأ أدّي لأبني أكل صلب وهو عنده {age} شهر؟",
                "إيه أحسن أكل لطفل عنده {age} شهر؟",
                "ينفع أدي مية لطفلي اللي عنده {age} شهر؟",
                "طفلي عنده {age} شهر، يحتاج كام وجبة في اليوم؟",
                "ابني عنده {age} شهر محتاج فيتامينات ولا لاء؟",
                "ازاي أعرف إن طفلي جعان وهو عنده {age} شهر؟",
                "ليه طفلي بيرفض الأكل في السن ده؟",
                "أعمل إيه لو طفلي مش بيأكل كويس؟",
                "طبيعي إن شهية الطفل تقل فجأة؟",
                "إيه الأكل الممنوع للرضع؟",
                "ينفع أدي عسل للطفل؟"
            ],
            "answer": [
                "في عمر {age} أشهر، يحتاج الطفل إلى الرضاعة كل 3-4 ساعات، أي حوالي 6-8 رضعات يومياً. لكن الكمية تختلف حسب وزن الطفل وشهيته، لذا راقب علامات الشبع والجوع.",
                "الكمية المناسبة لعمر {age} أشهر هي حوالي 150-180 مل لكل رضعة، بمعدل إجمالي يتراوح بين 750-900 مل يومياً. استشر طبيب الأطفال إذا كان طفلك يبدو جائعاً دائماً أو يرفض الرضاعة.",
                "يمكن البدء بإدخال الأطعمة الصلبة ابتداءً من عمر 4-6 أشهر، بشرط أن يكون الطفل قادراً على التحكم برأسه والجلوس بدعم. ابدأ بمهروس الخضروات مثل الكوسا والبطاطا الحلوة.",
                "الأطعمة المناسبة لعمر {age} أشهر: مهروس الخضروات (جزر، بطاطا، كوسا)، مهروس الفواكه (تفاح، موز، أفوكادو)، والحبوب المدعمة بالحديد مثل الأرز أو الشوفان. قدم نوعاً واحداً كل 3 أيام لمراقبة الحساسية.",
                "لا يُنصح بإعطاء الماء قبل 6 أشهر لأن حليب الأم أو الحليب الصناعي يلبي احتياجات السوائل. بعد 6 أشهر، يمكن تقديم 60-120 مل يومياً من الماء المغلي والمبرد، مع الوجبات.",
                "في عمر {age} أشهر، يحتاج الطفل إلى 3-4 وجبات صلبة يومياً مع استمرار الرضاعة الطبيعية أو الصناعية (حوالي 500-700 مل يومياً). عدد الوجبات يعتمد على شهية الطفل ونموه.",
                "يوصى باستشارة طبيب الأطفال حول الفيتامينات. غالباً ما تكون الرضاعة الطبيعية أو الحليب المدعم كافياً، لكن قد يوصي الطبيب بفيتامين (د) للرضع الذين يعتمدون على حليب الأم فقط.",
                "علامات الجوع عند الرضيع في عمر {age} أشهر: مص اليدين أو الأصابع، تحريك الرأس بحثاً عن الثدي أو الزجاجة (rooting)، إصدار أصوات الفم، وأخيراً البكاء. حاول إرضاعه عند أولى العلامات.",
                "رفض الطعام قد يكون بسبب التسنين أو التعب، حاول تقديم الطعام بشكل مختلف وليس إجبارياً.",
                "إذا كان الطفل لا يأكل جيداً، قدم وجبات صغيرة ومتكررة ولا تجبره. استشر طبيب الأطفال إذا استمر الرفض.",
                "نعم، قد تقل شهية الطفل أثناء النمو أو المرض، وهي ظاهرة طبيعية مؤقتة.",
                "تجنب العسل قبل عمر سنة، والمكسرات الكاملة، والأطعمة الصلبة الكبيرة، والأطعمة المسببة للاختناق.",
                "لا، العسل ممنوع قبل عمر سنة لأنه قد يسبب التسمم الغذائي (botulism)."
            ]
        },
        "en": {
            "question": [
                "How often should I feed my {age} month old baby?",
                "How much milk should a {age} month old drink?",
                "When to start solid foods for a {age} month old?",
                "What are the best foods for a {age} month old?",
                "Can I give water to my {age} month old?",
                "How many meals does a {age} month old need?",
                "Does my {age} month old need vitamins?",
                "What are hunger cues in a {age} month old?",
                "Does my baby refuse food at {age} months?",
                "What to do if my baby doesn't eat well?",
                "Is it normal for baby's appetite to drop suddenly?",
                "What foods should be avoided for infants?",
                "Can I give honey to my baby?"
            ],
            "colloquial": [
                "How many times a day does my {age} month baby need to eat?",
                "How much milk should I give my {age} month old?",
                "When can I start my {age} month old on solids?",
                "What's the best food for a {age} month baby?",
                "Can my {age} month old have water?",
                "How many meals for a {age} month old baby?",
                "Does my {age} month old baby need vitamins?",
                "How do I know my {age} month old is hungry?",
                "Why is my {age} month old refusing food?",
                "What should I do if my baby isn't eating well?",
                "Is it normal for baby's appetite to drop suddenly?",
                "What foods are dangerous for babies?",
                "Can I give honey to my baby?"
            ],
            "answer": [
                "At {age} months, babies need feeding every 3-4 hours, about 6-8 feeds per day. However, amounts vary; watch for hunger/fullness cues.",
                "The appropriate amount is around 150-180 ml per feed, total 750-900 ml daily. Consult your pediatrician if your baby seems always hungry or refuses feeds.",
                "Solid foods can be introduced from 4-6 months when baby can hold head up and sit with support. Start with pureed vegetables like sweet potato or zucchini.",
                "Best foods: pureed vegetables (carrots, potato), fruits (apple, banana, avocado), and iron-fortified cereals. Introduce one at a time for 3 days to check allergies.",
                "Water is not recommended before 6 months as milk meets all fluid needs. After 6 months, offer 60-120 ml of boiled cooled water daily with meals.",
                "At {age} months, babies need 3-4 solid meals daily plus breastmilk/formula (about 500-700 ml). Meal frequency depends on appetite and growth.",
                "Consult your pediatrician about vitamins. Breastfed babies may need vitamin D supplements; formula-fed usually get enough from formula.",
                "Hunger cues at {age} months: sucking hands/fingers, rooting (turning head toward breast/bottle), making mouth sounds, and crying. Try to feed at early cues.",
                "Food refusal may be due to teething or fatigue. Try different textures and don't force feed.",
                "Offer small, frequent meals and avoid pressure. Consult a pediatrician if refusal persists.",
                "Yes, appetite can temporarily decrease during growth spurts or illness.",
                "Avoid honey before 1 year, whole nuts, large hard foods, and choking hazards.",
                "No, honey is forbidden before 1 year due to risk of infant botulism."
            ]
        }
    },
    "growth": {
        "ar": {
            "question": [
                "ما هو الوزن الطبيعي لعمر {age} شهر؟",
                "ما هو الطول الطبيعي لعمر {age} شهر؟",
                "ما هو العمر الطبيعي لجلوس الطفل دون مساعدة؟",
                "هل نمو طفلي طبيعي في عمر {age} شهر؟",
                "ما هي مراحل التطور الحركي لعمر {age} شهر؟",
                "كم يجب أن يزيد وزن الطفل في الشهر {age}؟",
                "متى يبدأ الطفل بالوقوف مع دعم؟"
            ],
            "colloquial": [
                "الوزن المثالي لطفل عنده {age} شهر كام كيلو؟",
                "الطول الطبيعي لبيبي عنده {age} شهر قد إيه؟",
                "في سن كام الطفل بيقعد لوحده؟",
                "نمو طفلي طبيعي ولا لأ في عمر {age} شهر؟",
                "إيه مراحل التطور الحركي لطفل {age} شهر؟",
                "طفل {age} شهر المفروض يزيد كام كيلو في الشهر؟",
                "الطفل بيقف إمتى مع مسكة؟"
            ],
            "answer": [
                "الوزن الطبيعي لعمر {age} أشهر يتراوح بين 5-8 كغم حسب جنس الطفل، ونسبة طوله إلى وزنه. تختلف المعايير قليلاً بين البنات والأولاد، لذا راجع منحنيات النمو العالمية.",
                "الطول الطبيعي لعمر {age} أشهر يتراوح بين 55-65 سم تقريباً. النمو يحدث بشكل غير خطي، قد يزيد الطفل طولاً بسرعة في بعض الأشهر وأقل في أخرى.",
                "معظم الأطفال يبدأون الجلوس بدون دعم بين 6-8 أشهر. في عمر 9 أشهر، يكون 90% من الأطفال قادرين على الجلوس جيداً. ساعد طفلك بوضع الوسائد حوله.",
                "نعم، نمو طفلك طبيعي إذا كان يحقق المعالم الأساسية مثل رفع الرأس (شهرين)، التدحرج (4-6 أشهر)، الجلوس (6-8 أشهر). قارن وزنه وطوله بمخططات النمو المعتمدة.",
                "مراحل التطور الحركي الأساسية: رفع الرأس والكتفين (شهرين)، التدحرج من البطن للظهر (4 أشهر)، الجلوس (6-8)، الزحف (7-10)، الوقوف (9-12)، المشي (12-15 شهراً).",
                "متوسط زيادة الوزن الشهرية حوالي 500-700 غرام في الأشهر الأولى (0-6 أشهر)، ثم تتباطأ إلى 300-500 غرام شهرياً بين 6-12 شهراً. استشر الطبيب إذا كان النمو بطيئاً جداً.",
                "الطفل يبدأ بالوقوف مع الدعم (بمساعدة الأثاث أو يديك) عادة بين 9-12 شهراً. يمكنك تشجيعه بوضع ألعاب جذابة على الأريكة ليدفع نفسه للوقوف."
            ]
        },
        "en": {
            "question": [
                "What is the normal weight for a {age} month old?",
                "What is the normal height for a {age} month old?",
                "What is the typical age for a baby to sit independently?",
                "Is my baby's growth normal at {age} months?",
                "What are the motor development milestones for {age} months?",
                "How much weight should a {age} month old gain per month?",
                "When do babies start standing with support?"
            ],
            "colloquial": [
                "Normal weight for a {age} month baby?",
                "Average height for {age} month infant?",
                "When do babies sit up on their own?",
                "Is my {age} month growing normally?",
                "Motor milestones for a {age} month old?",
                "How much weight gain per month at {age} months?",
                "When do babies pull to stand?"
            ],
            "answer": [
                "Normal weight for {age} months ranges from 5-8 kg depending on gender and height. Use WHO growth charts for accurate comparison.",
                "Normal height is approximately 55-65 cm. Growth spurts happen at different times; don't worry if your baby is slightly above or below.",
                "Most babies sit independently between 6-8 months. By 9 months, 90% can sit well without support. Practice with pillows around them.",
                "Yes, if baby achieves key milestones: head lifting (2 months), rolling (4-6), sitting (6-8). Check weight and height on growth charts.",
                "Motor milestones: head/chest lifting (2m), rolling (4m), sitting (6-8m), crawling (7-10m), standing (9-12m), walking (12-15m).",
                "Average monthly weight gain: 500-700g in first 6 months, then 300-500g from 6-12 months. Consult pediatrician if very slow.",
                "Standing with support (cruising) usually begins between 9-12 months. Encourage by placing toys on a couch for baby to pull up."
            ]
        }
    },
    "crying": {
        "ar": {
            "question": [
                "لماذا يبكي طفلي بعمر {age} شهر كثيراً؟",
                "كيف أميز بكاء الجوع عن غيره؟",
                "هل البكاء المستمر في عمر {age} شهر طبيعي؟",
                "متى يكون البكاء مؤشر خطر؟",
                "ما هي أسباب المغص عند الرضع؟"
            ],
            "colloquial": [
                "ليه بيبي بتاعي عنده {age} شهر بيعيط كتير؟",
                "ازاي أفرق بين عياط الجوع والعياط العادي؟",
                "العياط المستمر لطفل {age} شهر طبيعي ولا لأ؟",
                "امتى العياط يبقى خطر على الطفل؟",
                "إيه أسباب المغص عند الرضع؟"
            ],
            "answer": [
                "البكاء هو وسيلة التواصل الأساسية للرضيع. قد يكون بسبب الجوع، الحفاض المبلل، التعب، الحاجة للتجشؤ، الشعور بالحر أو البرد، المغص، أو ألم التسنين. تحقق من هذه الأسباب واحداً تلو الآخر.",
                "بكاء الجوع عادة ما يكون منتظماً ويزداد حدة مع الوقت، وغالباً ما يصاحبه مص اليدين أو تحريك الفم كأنه يبحث عن الثدي. أما بكاء التعب فيكون متقطعاً مع فرك العينين.",
                "البكاء المستمر قد يكون طبيعياً إذا كان الطفل ينمو بشكل جيد ويأكل وينام بشكل مقبول. لكن إذا كان البكاء لا يهدأ ويستمر لأكثر من 3 ساعات يومياً لأكثر من 3 أيام في الأسبوع، فقد يكون مغصاً أو مشكلة طبية، استشر الطبيب.",
                "استشر الطبيب فوراً إذا كان البكاء حاداً أو عالياً غير معتاد، أو مصحوباً بحمى (أكثر من 38°C)، قيء شديد، إسهال، طفح جلدي، أو رفض الرضاعة لأكثر من 6 ساعات.",
                "المغص شائع جداً في الأشهر الأولى (2-4 أسابيع حتى 4 أشهر). أسبابه غير مؤكدة لكنها تشمل عدم نضج الجهاز الهضمي، حساسية الحليب، أو ابتلاع هواء زائد. جرب تدليك البطن بحركات دائرية، وضع الطفل على بطنه فوق ساعدك، أو إعطائه حماماً دافئاً."
            ]
        },
        "en": {
            "question": [
                "Why does my {age} month old cry so much?",
                "How to distinguish hunger cry from others?",
                "Is constant crying normal at {age} months?",
                "When is crying a warning sign?",
                "What causes colic in infants?"
            ],
            "colloquial": [
                "Why does my {age} month old cry all the time?",
                "How to tell hunger cry from other cries?",
                "Is it normal for a {age} month to cry constantly?",
                "When should I worry about crying?",
                "What causes colic?"
            ],
            "answer": [
                "Crying is the main way babies communicate. Causes: hunger, wet diaper, tiredness, need to burp, temperature discomfort, colic, or teething. Check each cause.",
                "Hunger cry is often rhythmic and escalates, with hand sucking or rooting. Tired cry is more intermittent with eye rubbing. Pain cry is sudden and high-pitched.",
                "Constant crying can be normal if baby eats and sleeps well. But if crying is inconsolable for >3 hours/day, >3 days/week, it may be colic. Consult doctor if concerned.",
                "Seek medical advice if crying is high-pitched, accompanied by fever (>38°C), vomiting, diarrhea, rash, or refusal to feed for >6 hours.",
                "Colic is common from 2 weeks to 4 months. Causes: immature digestive system, milk protein allergy, swallowed air. Try tummy massage, baby lying on forearm (colic hold), or warm bath."
            ]
        }
    },
    "temperature": {
        "ar": {
            "question": [
                "ما هي درجة حرارة الطفل الطبيعية في عمر {age} شهر؟",
                "متى تعتبر الحمى خطيرة؟",
                "كيف أقيس حرارة طفلي بدقة؟",
                "متى يجب الذهاب للطبيب بسبب الحرارة؟"
            ],
            "colloquial": [
                "درجة حرارة الطفل الطبيعية في سن {age} شهر قد إيه؟",
                "الحمى امتي بتكون خطيرة على البيبي؟",
                "ازاي أقيس حرارة طفلي صح؟",
                "امتي أروح للدكتور بسبب سخونة الطفل؟"
            ],
            "answer": [
                "درجة حرارة الطفل الطبيعية تتراوح بين 36.5 و 37.5 درجة مئوية (97.7-99.5 فهرنهايت). تختلف قليلاً حسب طريقة القياس (شرجية أعلى من فموية). راقب سلوك الطفل أكثر من الرقم.",
                "الحمى تعتبر خطيرة إذا تجاوزت 38°C (100.4°F) للأطفال أقل من 3 أشهر، أو 39°C (102.2°F) للأطفال 3-6 أشهر، أو 40°C (104°F) للأكبر سناً، أو إذا استمرت الحمى أكثر من 24 ساعة دون سبب واضح.",
                "لقياس الحرارة بدقة: للأطفال دون 6 أشهر استخدم ميزان حرارة رقمي شرجي (الأدق). للأكبر سناً يمكن استخدام الأذن أو الإبط. تجنب استخدام مقاييس الزئبق أو الشرائط الجبهية غير الدقيقة.",
                "اذهب للطبيب إذا كانت الحمى مرتفعة كما ذكر، أو استمرت أكثر من 24 ساعة (للأقل من سنتين) أو 3 أيام (للأكبر)، أو إذا ظهرت أعراض مثل: تشنجات، صعوبة تنفس، تيبس الرقبة، طفح جلدي، أو خمول شديد."
            ]
        },
        "en": {
            "question": [
                "What is a normal temperature for a {age} month old?",
                "When is fever dangerous?",
                "How to accurately measure my baby's temperature?",
                "When should I see a doctor for fever?"
            ],
            "colloquial": [
                "Normal baby temperature at {age} months?",
                "When is a fever dangerous for a baby?",
                "Best way to take baby's temperature?",
                "When to see a doctor for baby fever?"
            ],
            "answer": [
                "Normal temperature ranges from 36.5-37.5°C (97.7-99.5°F). Rectal readings are highest, axillary lowest. Monitor behavior more than exact number.",
                "Fever is dangerous if >38°C (100.4°F) for under 3 months, >39°C (102.2°F) for 3-6 months, >40°C (104°F) for older infants, or if lasting >24 hours without cause.",
                "For accuracy under 6 months: use digital rectal thermometer (gold standard). For older: tympanic (ear) or axillary. Avoid mercury or forehead strips.",
                "See doctor if fever meets dangerous thresholds, lasts >24h (under 2 years) or >3 days (older), or if accompanied by seizures, breathing difficulty, stiff neck, rash, or severe lethargy."
            ]
        }
    },
    "sleep": {
        "ar": {
            "question": [
                "كم ساعة ينام الطفل في عمر {age} شهر؟",
                "كيف أنظم نوم طفلي؟",
                "لماذا يستيقظ طفلي كثيراً ليلاً؟",
                "متى يبدأ الطفل بالنوم طوال الليل؟"
            ],
            "colloquial": [
                "طفلي عنده {age} شهر بينام كام ساعة في اليوم؟",
                "ازاي أظبط نوم طفلي؟",
                "ليه طفلي بيصحى كتير بالليل في عمر {age} شهر؟",
                "امتى الطفل ينام الليل كله من غير ما يصحى؟"
            ],
            "answer": [
                "في عمر {age} أشهر، ينام الطفل حوالي 14-16 ساعة يومياً موزعة على 3-4 قيلولات نهارية و8-10 ساعات ليلاً (مع استيقاظات للتغذية). مع تقدم العمر تقل عدد القيلولات.",
                "لتنظيم نوم طفلك: حافظ على روتين ثابت قبل النوم (حمام دافئ، قصة هادئة، غناء). ضع الطفل في السرير وهو نعسان لكن مستيقظ. اجعل الغرفة مظلمة وهادئة ودرجة حرارة معتدلة. تجنب المنبهات قبل النوم.",
                "الاستيقاظ الليلي طبيعي جداً في هذا العمر بسبب الجوع (لا يزال يحتاج رضعات ليلية)، أو الحفاض المبلل، أو مراحل النوم الخفيف التي تحدث كل 60-90 دقيقة. قد يكون أيضاً بسبب التسنين أو المرض.",
                "معظم الأطفال يبدأون بالنوم لفترات أطول ليلاً (6-8 ساعات متواصلة) بعد عمر 6 أشهر، لكن هذا يختلف كثيراً. حوالي 50-60% من الأطفال في عمر 6-12 شهراً ينامون 8 ساعات متواصلة. الصبر والممارسات الجيدة تساعد."
            ]
        },
        "en": {
            "question": [
                "How many hours does a {age} month old sleep?",
                "How to regulate my baby's sleep?",
                "Why does my baby wake up often at night?",
                "When do babies start sleeping through the night?"
            ],
            "colloquial": [
                "How many hours of sleep for {age} month baby?",
                "How to get my baby on a sleep schedule?",
                "Why does my {age} month old wake up so much at night?",
                "When will my baby sleep through the night?"
            ],
            "answer": [
                "At {age} months, babies sleep about 14-16 hours total: 3-4 naps (1-2 hours each) and 8-10 hours night (with wakes for feeding). Naps decrease with age.",
                "To regulate sleep: consistent bedtime routine (warm bath, story, lullaby). Put baby down drowsy but awake. Dark, cool, quiet room. Avoid screens before bed.",
                "Night wakings are normal due to hunger (still needs night feeds), wet diaper, or light sleep phases every 60-90 minutes. Also teething or illness.",
                "Most babies start sleeping longer stretches (6-8 consecutive hours) after 6 months, but varies. About 50-60% of 6-12 month olds sleep 8 hours straight. Patience and good sleep hygiene help."
            ]
        }
    },
    "vaccination": {
        "ar": {
            "question": [
                "ما هي تطعيمات عمر {age} شهر؟",
                "هل التطعيم آمن لطفلي؟",
                "ما هي الآثار الجانبية للتطعيم؟",
                "متى يجب تأجيل التطعيم؟"
            ],
            "colloquial": [
                "إيه التطعيمات اللي بتاخد في سن {age} شهر؟",
                "التطعيم أمان على طفلي ولا لأ؟",
                "إيه أضرار التطعيم الجانبية؟",
                "امتى أأجل تطعيم طفلي؟"
            ],
            "answer": [
                "في عمر {age} أشهر، تختلف التطعيمات حسب جدول بلدك. عموماً: عند شهرين: شلل الأطفال (IPV)، الثلاثي البكتيري (DTaP)، المستدمية النوع ب (Hib)، المكورات الرئوية (PCV)، والتهاب الكبد ب. عند 4 و6 أشهر جرعات معززة. استشر مركز التطعيم المحلي لديك.",
                "نعم، التطعيمات آمنة وفعالة وتحمي طفلك من أمراض خطيرة قد تؤدي إلى الوفاة أو الإعاقة. مكوناتها تخضع لاختبارات صارمة. الآثار الجانبية الخطيرة نادرة جداً (أقل من 1 في المليون). فوائد التطعيم تفوق المخاطر بكثير.",
                "الآثار الجانبية الشائعة والتطعيم: احمرار أو تورم أو ألم في مكان الحقنة، حمى خفيفة (37.5-38.5)، بكاء أو تهيج، نعاس. تزول خلال 24-48 ساعة. نادراً: حمى مرتفعة أو حساسية شديدة (اطلب الطبيب فوراً).",
                "يؤجل التطعيم مؤقتاً إذا كان الطفل يعاني من حمى شديدة (أكثر من 38.5°C) أو مرض حاد يتطلب دخول المستشفى. لكن لا تؤجل التطعيم لنزلة برد خفيفة أو حمى منخفضة. استشر طبيبك قبل التأجيل."
            ]
        },
        "en": {
            "question": [
                "What vaccines are given at {age} months?",
                "Is vaccination safe for my baby?",
                "What are the side effects of vaccination?",
                "When should vaccination be delayed?"
            ],
            "colloquial": [
                "What shots at {age} months?",
                "Are vaccines safe for my baby?",
                "Common vaccine side effects?",
                "When to postpone baby's vaccines?"
            ],
            "answer": [
                "At {age} months, typical vaccines: 2 months: IPV (polio), DTaP, Hib, PCV, HepB. 4 & 6 months: boosters. Check your country's schedule as it varies.",
                "Yes, vaccines are safe and effective, preventing serious diseases. Severe side effects extremely rare (<1/million). Benefits far outweigh risks.",
                "Common side effects: redness/swelling at injection site, mild fever (37.5-38.5°C), fussiness, drowsiness. Resolve in 24-48 hours. Rare: high fever or allergic reaction (seek immediate care).",
                "Delay vaccination if baby has high fever (>38.5°C) or severe acute illness. Do not delay for mild cold or low-grade fever. Consult doctor before delaying."
            ]
        }
    },
    "motor_skills": {
        "ar": {
            "question": [
                "متى يتعلم الطفل مهارة الزحف على أربع؟",
                "ما هي المهارات الحركية الدقيقة لعمر {age} شهر؟",
                "كيف أشجع طفلي على الحركة والزحف؟",
                "متى يبدأ الطفل بالحبو؟",
                "لماذا طفلي لا يحبو في عمر {age} شهر؟",
                "هل تأخر الحبو مشكلة؟",
                "متى يبدأ الطفل بالمشي؟",
                "كيف أشجع طفلي على المشي؟",
                "هل استخدام المشاية آمن؟"
            ],
            "colloquial": [
                "الطفل بيتعلم يزحف إمتى؟",
                "إيه المهارات الحركية الدقيقة في سن {age} شهر؟",
                "ازاي أخلي طفلي يتحرك ويزحف؟",
                "البيبي بيحبي امتى؟",
                "ليه طفلي مش بيحبي لحد دلوقتي؟",
                "تأخر الحبو طبيعي؟",
                "الطفل بيمشي امتى؟",
                "أساعد طفلي يمشي إزاي؟",
                "المشاية كويسة ولا لأ؟"
            ],
            "answer": [
                "الزحف على الأربع يبدأ عادة بين 7-10 أشهر، لكن بعض الأطفال يتخطون هذه المرحلة تماماً وينتقلون إلى السحب أو المشي مباشرة. لا تقلق إذا كان طفلك يزحف بطريقة غير تقليدية (كالدحرجة أو الزحف على المؤخرة).",
                "المهارات الحركية الدقيقة لعمر {age} أشهر: الإمساك بالأشياء (بقبضة اليد)، نقل الألعاب من يد لأخرى، الإمساك بالأشياء الصغيرة بين الإبهام والسبابة (قرصة الأصابع) يبدأ حوالي 8-10 أشهر. يمكن تشجيعه بألعاب ذات أجزاء كبيرة وآمنة.",
                "لتشجيع طفلك على الحركة والزحف: ضعيه على بطنه (tummy time) عدة مرات يومياً لبناء عضلات الرقبة والذراعين. ضعي ألعابه المفضلة على بعد مسافة قصيرة ليحاول الوصول إليها. استخدمي مرآة أمامه أو ألعاباً تضيء وتصدر صوتاً لجذب انتباهه.",
                "الحبو يبدأ عادة بين 7-10 أشهر، لكن بعض الأطفال لا يحبو ويكون ذلك طبيعياً.",
                "عدم الحبو في عمر {age} قد يكون طبيعياً إذا كان الطفل يتحرك بطرق أخرى مثل الزحف أو التدحرج.",
                "تأخر الحبو ليس بالضرورة مشكلة طالما الطفل يحقق باقي المهارات الحركية.",
                "المشي يبدأ عادة بين 12-15 شهراً، وقد يتأخر قليلاً عند بعض الأطفال.",
                "شجع الطفل على المشي بوضع ألعاب بعيدة قليلاً ودعمه أثناء الوقوف.",
                "لا يُنصح باستخدام المشاية لأنها قد تؤخر التطور الحركي وتسبب حوادث."
            ]
        },
        "en": {
            "question": [
                "When do babies learn to crawl on all fours?",
                "What fine motor skills at {age} months?",
                "How to encourage my baby to move and crawl?",
                "When does a baby start crawling?",
                "Why isn't my {age} month old crawling?",
                "Is delayed crawling a problem?",
                "When do babies start walking?",
                "How to encourage my baby to walk?",
                "Is a baby walker safe?"
            ],
            "colloquial": [
                "When does a baby start crawling?",
                "Fine motor skills for {age} month old?",
                "How to help my baby crawl?",
                "When do babies crawl?",
                "Why is my baby not crawling yet?",
                "Is late crawling normal?",
                "When do babies walk?",
                "How to help my baby walk?",
                "Are baby walkers safe?"
            ],
            "answer": [
                "Crawling on all fours usually starts between 7-10 months, though some babies skip it and go straight to pulling up and walking. Don't worry if crawling is non-traditional (scooting, rolling).",
                "Fine motor skills at {age} months: grasping objects (palmar grasp), transferring toys hand to hand, pincer grasp (thumb+forefinger) around 8-10 months. Encourage with safe, chunky toys.",
                "To encourage crawling: give frequent tummy time to strengthen neck and arms. Place favorite toys just out of reach. Use mirrors or light-up/sound toys to attract attention. Never force; make it fun.",
                "Crawling typically starts between 7-10 months, but some babies never crawl and that's normal.",
                "Not crawling at {age} months may be normal if baby moves in other ways (scooting, rolling).",
                "Delayed crawling is not necessarily a problem as long as other motor skills are achieved.",
                "Walking typically begins between 12-15 months, with some variation.",
                "Encourage walking by placing toys slightly away and supporting baby while standing.",
                "Baby walkers are not recommended as they can delay motor development and cause accidents."
            ]
        }
    },
    "cognitive": {
        "ar": {
            "question": [
                "متى يبدأ الطفل بالابتسام استجابة للوجه المألوف؟",
                "كيف ألعب مع طفلي في عمر {age} شهر لتنمية ذكائه؟",
                "ما هي العلامات الإدراكية الطبيعية في عمر {age} شهر؟"
            ],
            "colloquial": [
                "البيبي بيبتدي يبتسم إمتى؟",
                "ازاي ألعب مع طفلي عشان عقله ينمو في سن {age} شهر؟",
                "إيه علامات الذكاء الطبيعية لطفل {age} شهر؟"
            ],
            "answer": [
                "الابتسام الاجتماعي (رداً على الوجه المألوف أو الصوت) يبدأ حوالي الشهرين، لكن بعض الأطفال يبتسمون مبكراً (منذ 6 أسابيع). الابتسام غير المقصود (غاز) يحدث منذ الولادة. إذا لم يبتسم طفلك اجتماعياً بعمر 3 أشهر، استشر طبيب الأطفال.",
                "في عمر {age} أشهر، يمكنك لعب: ألعاب التقليد (كرر أصواته وحركاته)، ألعاب الغميضة (غط وجهك ثم اكشفه)، تقديم كتب ذات ألوان متباينة (أبيض وأسود ثم ألوان زاهية)، تعليق الألعاب المتحركة فوق سريره، والتحدث معه باستمرار. كل هذا يحفز التطور الإدراكي.",
                "العلامات الإدراكية الطبيعية لعمر {age} أشهر: تتبع الأشياء المتحركة بعينيه (يبدأ من شهرين)، الاستجابة للأصوات المألوفة، الوصول إلى الأشياء وإمساكها (4-6 أشهر)، البحث عن الألعاب المخفية جزئياً (بدء مفهوم بقاء الشيء) حوالي 8 أشهر، وتقليد التصفيق أو حركات بسيطة (9-12 شهراً)."
            ]
        },
        "en": {
            "question": [
                "When do babies start smiling back at familiar faces?",
                "How to play with my {age} month old to boost cognition?",
                "What are normal cognitive milestones at {age} months?"
            ],
            "colloquial": [
                "When do babies smile socially?",
                "Best play activities for {age} month brain development?",
                "Normal cognitive signs for {age} month?"
            ],
            "answer": [
                "Social smiling (in response to familiar face/voice) starts around 2 months. Reflexive smiling from birth. If no social smile by 3 months, consult pediatrician.",
                "At {age} months: imitation games (copy his sounds/actions), peekaboo, high-contrast books (black/white then bright colors), mobiles, constant talking. These stimulate cognitive growth.",
                "Normal cognitive signs: tracks moving objects (from 2 months), responds to familiar sounds, reaches for and grasps objects (4-6 months), searches for partially hidden objects (object permanence starts ~8 months), imitates clapping or simple gestures (9-12 months)."
            ]
        }
    },
    "safety": {
        "ar": {
            "question": [
                "كيف أحمي طفلي في عمر {age} شهر من الأخطار المنزلية؟",
                "ما هي الأشياء الخطيرة على الطفل في عمر {age} شهر؟",
                "هل يمكن أن يختنق طفلي أثناء النوم؟",
                "كيف أتجنب اختناق الطفل بالطعام؟",
                "ما هي وضعية النوم الآمنة للرضيع؟",
                "هل الألعاب الصغيرة خطر على طفلي؟",
                "كيف أحمي طفلي عندما يبدأ الحبو؟",
                "هل ترك الطفل وحده على السرير آمن؟"
            ],
            "colloquial": [
                "إزاي أحمي طفلي من الحاجات الخطرة في البيت؟",
                "إيه الحاجات اللي ممكن تأذي البيبي في السن ده؟",
                "هل ممكن البيبي يختنق وهو نايم؟",
                "أمنع الاختناق في الأكل إزاي؟",
                "أنوم البيبي إزاي بشكل آمن؟",
                "الألعاب الصغيرة خطر؟",
                "أعمل إيه لما البيبي يبدأ يحبي؟",
                "ينفع أسيب البيبي لوحده على السرير؟"
            ],
            "answer": [
                "يجب تأمين المنزل بإبعاد الأشياء الحادة والصغيرة، تغطية المقابس، وإغلاق الأدراج. راقب الطفل دائماً خاصة بعد بدء الحركة.",
                "الأشياء الخطيرة تشمل: العملات، الأزرار، الألعاب الصغيرة، الأسلاك، المواد الكيميائية، والمياه الساخنة.",
                "لتقليل خطر الاختناق: ضع الطفل على ظهره أثناء النوم، بدون وسائد أو بطاطين ثقيلة.",
                "لتجنب الاختناق بالطعام: قدم قطع صغيرة جداً، وتجنب المكسرات والعنب الكامل، وراقب الطفل أثناء الأكل.",
                "الوضعية الآمنة للنوم هي على الظهر على سطح مستوٍ بدون وسائد أو ألعاب.",
                "نعم، الألعاب الصغيرة جداً قد تسبب الاختناق، تأكد أن اللعبة أكبر من فم الطفل.",
                "عند بدء الحبو، أغلق السلالم، أبعد الأسلاك، وركب حواجز حماية.",
                "لا، لا تترك الطفل وحده على السرير لأنه قد يسقط حتى لو لم يتحرك كثيراً."
            ]
        },
        "en": {
            "question": [
                "How to protect my {age} month old from home hazards?",
                "What are dangerous things for a {age} month old?",
                "Can my baby choke while sleeping?",
                "How to prevent choking on food?",
                "What is the safe sleep position for infants?",
                "Are small toys dangerous for my baby?",
                "How to baby-proof when crawling starts?",
                "Is it safe to leave baby alone on the bed?"
            ],
            "colloquial": [
                "How to keep my baby safe at home?",
                "What things can hurt my baby at this age?",
                "Can baby choke while sleeping?",
                "How to prevent choking during feeding?",
                "How to put baby to sleep safely?",
                "Are small toys a choking hazard?",
                "What to do when baby starts crawling?",
                "Can I leave baby alone on the bed?"
            ],
            "answer": [
                "Secure your home by removing sharp/small objects, covering outlets, and locking drawers. Always supervise, especially after baby starts moving.",
                "Dangerous items: coins, buttons, small toys, cords, chemicals, and hot water.",
                "To reduce choking risk: place baby on back to sleep, no pillows or heavy blankets.",
                "To prevent choking on food: offer very small pieces, avoid nuts and whole grapes, supervise during meals.",
                "Safe sleep position: on back, firm mattress, no pillows, toys, or loose bedding.",
                "Yes, very small toys can cause choking. Ensure toys are larger than baby's mouth.",
                "When crawling starts: block stairs, secure cords, install safety gates.",
                "No, never leave baby alone on a bed as they can fall even if not moving much."
            ]
        }
    },
    "behavior": {
        "ar": {
            "question": [
                "لماذا يعض طفلي في عمر {age} شهر؟",
                "لماذا يرمي طفلي الأشياء؟",
                "كيف أتعامل مع عصبية الطفل؟",
                "هل من الطبيعي أن يخاف طفلي من الغرباء؟",
                "كيف أعلم طفلي كلمة لا؟",
                "لماذا يصرخ طفلي كثيراً؟"
            ],
            "colloquial": [
                "ليه طفلي بيعض؟",
                "ليه بيرمي كل حاجة؟",
                "أتعامل إزاي مع عصبية البيبي؟",
                "خوف الطفل من الناس طبيعي؟",
                "أعلمه كلمة لأ إزاي؟",
                "ليه بيصرخ كتير؟"
            ],
            "answer": [
                "العض قد يكون بسبب التسنين أو التعبير عن المشاعر. حاول تهدئته وتوفير ألعاب للتسنين.",
                "رمي الأشياء جزء من التعلم والاستكشاف عند الطفل.",
                "تعامل بهدوء مع عصبية الطفل وقدم له الراحة والاهتمام.",
                "نعم، الخوف من الغرباء طبيعي ويظهر عادة بعد 6 أشهر.",
                "استخدم كلمة 'لا' بحزم وهدوء مع توضيح السبب.",
                "الصراخ وسيلة للتعبير أو لجذب الانتباه في هذا العمر."
            ]
        },
        "en": {
            "question": [
                "Why does my {age} month old bite?",
                "Why does my baby throw things?",
                "How to handle baby's fussiness?",
                "Is stranger anxiety normal at this age?",
                "How to teach my baby 'no'?",
                "Why does my baby scream a lot?"
            ],
            "colloquial": [
                "Why is my baby biting?",
                "Why does my baby throw everything?",
                "How to calm a fussy baby?",
                "Is fear of strangers normal?",
                "How to say no to my baby?",
                "Why does my baby scream so much?"
            ],
            "answer": [
                "Biting may be due to teething or expressing emotions. Soothe and provide teething toys.",
                "Throwing things is part of learning and exploration.",
                "Stay calm, comfort, and give attention to a fussy baby.",
                "Yes, stranger anxiety is normal and typically appears after 6 months.",
                "Use 'no' firmly but calmly, and explain the reason briefly.",
                "Screaming is a way to express or get attention at this age."
            ]
        }
    },
    "emergency": {
        "ar": {
            "question": [
                "ماذا أفعل إذا اختنق طفلي؟",
                "ماذا أفعل إذا سقط طفلي؟",
                "متى أذهب للطوارئ؟"
            ],
            "colloquial": [
                "أعمل إيه لو البيبي اتخنق؟",
                "لو الطفل وقع أتصرف إزاي؟",
                "امتى أروح الطوارئ؟"
            ],
            "answer": [
                "إذا اختنق الطفل، حاول إخراج الجسم الغريب فوراً، وإذا لم يستجب اتصل بالإسعاف فوراً.",
                "إذا سقط الطفل، راقبه لأي أعراض مثل القيء أو فقدان الوعي واستشر الطبيب.",
                "اذهب للطوارئ إذا كان هناك صعوبة تنفس، تشنجات، فقدان وعي، أو حمى شديدة."
            ]
        },
        "en": {
            "question": [
                "What to do if my baby chokes?",
                "What to do if my baby falls?",
                "When to go to the emergency room?"
            ],
            "colloquial": [
                "What if my baby is choking?",
                "My baby fell, what should I do?",
                "When should I take my baby to ER?"
            ],
            "answer": [
                "If baby chokes, try to remove the object immediately. If not responding, call emergency services.",
                "If baby falls, monitor for vomiting, loss of consciousness, and consult a doctor.",
                "Go to ER if there is difficulty breathing, seizures, loss of consciousness, or high fever."
            ]
        }
    }
}

# ============================================================================
# باقي الكود (دوال التحسين والتوليد)
# ============================================================================

age_groups = ["0-3", "4-6", "7-9", "10-12", "13-15", "16-18", "19-21", "22-24"]

def paraphrase_ar(text):
    replacements = {
        "كم مرة": "قد ايه مرة",
        "ما هي": "ايه هي",
        "طفلي": "البيبي بتاعي",
        "عمر": "سن",
        "هل يمكن": "ينفع",
        "متى": "امتى",
        "لماذا": "ليه"
    }
    new_text = text
    for k, v in replacements.items():
        if k in new_text:
            new_text = new_text.replace(k, v)
            break
    if new_text == text:
        new_text = "ممكن اعرف " + text
    return new_text

def paraphrase_en(text):
    replacements = {
        "how often": "how many times",
        "how much": "what amount of",
        "my baby": "my infant",
        "month old": "month old baby",
        "when to start": "when can I start"
    }
    new_text = text
    for k, v in replacements.items():
        if k in new_text.lower():
            new_text = new_text.replace(k, v)
            break
    if new_text == text:
        new_text = "please tell me " + text
    return new_text

def add_noise_ar(text):
    if random.random() > 0.3:
        return text
    noise_map = {
        "طفلي": "طفليي",
        "حليب": "حلب",
        "رضاعة": "رضاعه",
        "كم": "كام",
        "متى": "امتى",
        "لماذا": "ليش"
    }
    for k, v in noise_map.items():
        if k in text:
            return text.replace(k, v, 1)
    if len(text) > 5:
        idx = random.randint(0, len(text)-1)
        return text[:idx] + text[idx+1:]
    return text

def add_noise_en(text):
    if random.random() > 0.3:
        return text
    noise_map = {
        "baby": "babby",
        "milk": "milkk",
        "feed": "fed",
        "how": "hwo",
        "why": "y"
    }
    for k, v in noise_map.items():
        if k in text.lower():
            return text.replace(k, v, 1)
    if len(text) > 5:
        idx = random.randint(0, len(text)-1)
        return text[:idx] + text[idx+1:]
    return text

def to_franco_ar(text):
    if random.random() > 0.2:
        return text
    mapping = {
        'ا': 'a', 'ب': 'b', 'ت': 't', 'ث': 'th', 'ج': 'g', 'ح': '7', 'خ': '5',
        'د': 'd', 'ذ': 'th', 'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh', 'ص': '9',
        'ض': '9\'', 'ط': '6', 'ظ': '6\'', 'ع': '3', 'غ': 'gh', 'ف': 'f', 'ق': '2',
        'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n', 'ه': 'h', 'و': 'w', 'ي': 'y'
    }
    franco = []
    for ch in text:
        if ch in mapping:
            franco.append(mapping[ch])
        else:
            franco.append(ch)
    return ''.join(franco)

def to_franco_en(text):
    if random.random() > 0.2:
        return text
    replacements = {
        "you": "u", "are": "r", "for": "4", "to": "2",
        "too": "2", "before": "b4", "why": "y"
    }
    words = text.split()
    new_words = [replacements.get(w.lower(), w) for w in words]
    return " ".join(new_words)

def augment_question(q, lang):
    variants = [q]
    if lang == "ar":
        variants.append(paraphrase_ar(q))
        variants.append(add_noise_ar(q))
        variants.append(to_franco_ar(q))
        variants.append("عايز اعرف " + q)
        variants.append(q + " بسرعة")
    else:
        variants.append(paraphrase_en(q))
        variants.append(add_noise_en(q))
        variants.append(to_franco_en(q))
        variants.append("I need to know " + q)
        variants.append(q + " please")
    return list(set(variants))

def generate_multi_intent(question, intent):
    if random.random() > 0.15:
        return [question], [intent]
    other_intents = [i for i in templates.keys() if i != intent]
    if not other_intents:
        return [question], [intent]
    second_intent = random.choice(other_intents)
    if intent == "crying" and second_intent == "sleep":
        new_q = f"{question} ومش بينام كويس"
    elif intent == "feeding" and second_intent == "growth":
        new_q = f"{question} ووزنه خفيف"
    else:
        new_q = f"{question} و{second_intent}"
    return [new_q], [intent, second_intent]

def generate_uncertain_answer(base_answer, lang):
    if random.random() > 0.1:
        return base_answer
    uncertain = " لكن هذه الأعراض قد تستدعي استشارة طبيب." if lang == "ar" else " However, these symptoms may require a doctor's consultation."
    return base_answer + uncertain

def generate_ranking_data(question, correct_answer, wrong_answers_list, lang):
    if random.random() > 0.2:
        return None
    wrong = random.sample(wrong_answers_list, min(2, len(wrong_answers_list)))
    return {
        "question": question,
        "correct_answer": correct_answer,
        "wrong_answers": wrong
    }

def generate_qa_pairs():
    dataset = []
    chat_dataset = []
    ranking_data = []
    counter = 1
    all_answers = []

    for intent, langs in templates.items():
        for lang, content in langs.items():
            questions_fusha = content["question"]
            questions_coll = content.get("colloquial", [])
            answers = content["answer"]

            for age_group in age_groups:
                start_age, end_age = map(int, age_group.split('-'))
                avg_age = (start_age + end_age) // 2

                all_q_templates = questions_fusha + questions_coll
                for idx, q_template in enumerate(all_q_templates):
                    base_q = q_template.format(age=avg_age)
                    ans_template = answers[idx % len(answers)]
                    base_answer = ans_template.format(age=avg_age)
                    all_answers.append(base_answer)

                    for q_variant in augment_question(base_q, lang):
                        dataset.append({
                            "id": counter,
                            "age_group": age_group,
                            "avg_age": avg_age,
                            "language": lang,
                            "intent": intent,
                            "question": q_variant,
                            "answer": base_answer,
                            "uncertain": False
                        })
                        if random.random() < 0.1:
                            dataset.append({
                                "id": counter+100000,
                                "age_group": age_group,
                                "avg_age": avg_age,
                                "language": lang,
                                "intent": intent,
                                "question": q_variant,
                                "answer": generate_uncertain_answer(base_answer, lang),
                                "uncertain": True
                            })

                        multi_qs, multi_intents = generate_multi_intent(q_variant, intent)
                        for mq, mint in zip(multi_qs, multi_intents):
                            dataset.append({
                                "id": counter+200000,
                                "age_group": age_group,
                                "avg_age": avg_age,
                                "language": lang,
                                "intent": mint,
                                "question": mq,
                                "answer": base_answer,
                                "uncertain": False
                            })

                        chat_dataset.append({
                            "id": counter,
                            "messages": [
                                {"role": "system", "content": f"أنت مساعد أطفال. تحدث بـ {lang}." if lang=='ar' else f"You are a pediatric assistant. Respond in {lang}."},
                                {"role": "user", "content": q_variant},
                                {"role": "assistant", "content": base_answer}
                            ]
                        })

                        rank = generate_ranking_data(q_variant, base_answer, all_answers, lang)
                        if rank:
                            ranking_data.append(rank)

                        counter += 1

    with open("data/qa_dataset.json", "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    with open("data/chat_dataset.json", "w", encoding="utf-8") as f:
        json.dump(chat_dataset, f, ensure_ascii=False, indent=2)
    with open("data/ranking_data.json", "w", encoding="utf-8") as f:
        json.dump(ranking_data, f, ensure_ascii=False, indent=2)

    print(f"✅ Generated {len(dataset)} QA pairs")
    print(f"✅ Generated {len(chat_dataset)} chat dialogs")
    print(f"✅ Generated {len(ranking_data)} ranking samples")
    return dataset, chat_dataset, ranking_data

if __name__ == "__main__":
    generate_qa_pairs()