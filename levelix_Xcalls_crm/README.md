# XCall CRM

XCall qo'ng'iroqlarini CRM lidlariga bog'laydi: qo'ng'iroq ma'lumoti va audio yozuvi to'g'ridan-to'g'ri lid ustida ko'rinadi. **XCall Connector** moduliga qo'shimcha.

---

## 🇺🇿 O'zbekcha

**Nima qiladi**
Har bir qo'ng'iroqni tegishli CRM lidiga o'zi bog'laydi. Sotuvchi lidni ochib, qachon gaplashilgani, qancha davom etgani va yozuvини bir joyda ko'radi va tinglaydi.

**Qanday ishlaydi**
- Qo'ng'iroq kelganda uning raqami bo'yicha mos lid topiladi; topilmasa yangi lid yaratiladi.
- Qo'ng'iroq shu lidга yozuv sifatida qo'shiladi, audio esa lidга biriktiriladi.
- Operatorlarni Odoo foydalanuvchilariga moslash mumkin — shunda qo'ng'iroq to'g'ri xodimга tegishli bo'ladi.

**Qanday ishlatiladi**
1. Modulni o'rnating (Connector avval o'rnatilган bo'lishi kerak).
2. Sozlamada operatorlarni Odoo foydalanuvchilarига bog'lang.
3. Endi qo'ng'iroqlar lidlarга o'zi tushadi — lidni ochib audioни tinglang.

**Talab**
XCall Connector moduli va ishlaydigan XCall ulanishi.

---

## 🇷🇺 Русский

**Что делает**
Автоматически привязывает каждый звонок к нужному лиду CRM. Менеджер открывает лид и в одном месте видит, когда был разговор, сколько длился, и может прослушать запись.

**Как работает**
- При звонке по номеру находится подходящий лид; если его нет — создаётся новый.
- Звонок добавляется к лиду как запись, а аудио прикрепляется к лиду.
- Операторов можно сопоставить с пользователями Odoo — тогда звонок закрепляется за нужным сотрудником.

**Как пользоваться**
1. Установите модуль (сначала должен быть установлен Connector).
2. В настройках сопоставьте операторов с пользователями Odoo.
3. Теперь звонки сами попадают на лиды — откройте лид и прослушайте запись.

**Требуется**
Модуль XCall Connector и рабочее подключение к XCall.

---

## 🇬🇧 English

**What it does**
Automatically links each call to the right CRM lead. A salesperson opens the lead and sees, in one place, when the call happened, how long it lasted, and can play the recording.

**How it works**
- When a call comes in, its number is matched to a lead; if none is found, a new lead is created.
- The call is added to that lead as a record, and the audio is attached to the lead.
- Operators can be mapped to Odoo users, so each call is credited to the right employee.

**How to use**
1. Install the module (Connector must be installed first).
2. In settings, map operators to Odoo users.
3. Calls now land on leads on their own — open a lead and play the recording.

**Requirements**
The XCall Connector module and a working XCall connection.
