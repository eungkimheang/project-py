# Restaurant Management System (Python + Flask + JSON)

## តម្រូវការ
- Python 3.10 ឬថ្មីជាងនេះ
- Flask

## ដំឡើង
បើក Terminal នៅក្នុង Folder គម្រោង៖

```bash
python -m venv venv
```

Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

ដំឡើង Flask:
```bash
pip install -r requirements.txt
```

បើកកម្មវិធី:
```bash
python app.py
```

បើក Browser ទៅ:
http://127.0.0.1:5000

## មុខងារ
- Dashboard: ចំនួនមុខម្ហូប តុ កម្ម៉ង់ និងចំណូលថ្ងៃនេះ។
- Menu: បន្ថែម កែប្រែ លុប និងស្វែងរកមុខម្ហូប។
- Tables: បន្ថែមតុ និងកែស្ថានភាព Available / Occupied / Reserved។
- Orders: បង្កើតកម្ម៉ង់ សម្រាប់អង្គុយញ៉ាំ ឬ Takeaway។
- Payment: បង់ប្រាក់ គណនាប្រាក់អាប់ និងបញ្ចប់ការកម្ម៉ង់។
- JSON: រក្សាទុកក្នុង data/menu.json, data/tables.json, data/orders.json។

## សេចក្តីពន្យល់ខ្លី
- app.py: Flask routes និង business logic។
- utils/storage.py: អាន/សរសេរឯកសារ JSON។
- templates/: HTML pages ដែលប្រើ Jinja2។
- static/style.css: រចនាប័ទ្មគេហទំព័រ។
- data/: ឯកសាររក្សាទុកទិន្នន័យ។

## ចំណាំសុវត្ថិភាព
គម្រោងនេះសម្រាប់ការសិក្សា និងដំណើរការលើ local computer។ មុនដាក់ប្រើលើ Internet ឬក្នុងហាងពិត ត្រូវបន្ថែម login/roles, CSRF protection, secret key ពី environment, backup, transaction locking និងការត្រួតពិនិត្យសុវត្ថិភាព។ កុំប្រើ Flask debug mode លើ production។
