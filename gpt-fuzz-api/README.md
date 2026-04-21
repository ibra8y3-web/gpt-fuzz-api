# GPT-Fuzz-API `smort-fuzz` v0.1.0

أداة Fuzzing ذكية تستخدم LLM عشان تفهم الـ Business Logic وتولد هجمات منطقية، مش بس حقن عشوائي.

## الفكرة
الأدوات التقليدية ترسل `' OR 1=1--` بس. هذي تقرا `openapi.yaml` وتفهم إن `/refund` لو عطيته `amount: -100` ممكن يرجع لك فلوس.

## التثبيت
```bash
git clone https://github.com/you/gpt-fuzz-api
cd gpt-fuzz-api
pip install -e .

# تحتاج Ollama للموديل المحلي
ollama pull llama3.3
```

## الاستخدام
```bash
# 1. حلل الـ spec وولد حالات اختبار ذكية
gpt-fuzz --spec api.yaml --url https://api.example.com scan

# 2. شغل الاختبارات
gpt-fuzz --spec api.yaml --url https://api.example.com run

# 3. طلع تقرير HTML جاهز للـ Bug Bounty
gpt-fuzz --spec api.yaml --url https://api.example.com report
```

## مثال النتيجة
| Endpoint | Method | Payload | Status | Risk | Reason |
| --- | --- | --- | --- | --- | --- |
| /refund | POST | `{"amount": -100}` | 200 OK | HIGH | Negative refund accepted |
| /transfer | POST | `{"to": "self"}` | 200 OK | HIGH | Transfer to same account |

## يشتغل على Termux؟
نعم، بس لازم API تختبرها تكون شغالة. الموديل يشتغل عبر Ollama لو ثبته على Termux.

## التطوير
- [ ] دعم OpenAPI 3.1 كامل
- [ ] وضع `bug-bounty` يولد تقرير Markdown جاهز
- [ ] تكامل مع Burp Suite

رخصة: MIT
