# XCall Connector

XCall — jamoangiz telefon qo'ng'iroqlarini yozib boradigan xizmat. Bu modul Odoo'ni XCall'ga ulaydi va qo'ng'iroqlarni avtomatik Odoo'ga olib keladi.

---

## 🇺🇿 O'zbekcha

**Nima qiladi**
Odoo'ni XCall serveringizga bir marta ulaydi. Shundan so'ng jamoangiz qilgan va qabul qilgan har bir qo'ng'iroq Odoo'da o'zi paydo bo'ladi — qo'lda hech narsa kiritish shart emas.

**Qanday ishlaydi**
- Har bir kompaniya uchun XCall server manzili va kalitini kiritasiz.
- "Ulanish" tugmasi bosilganda Odoo XCall bilan bog'lanib, qo'ng'iroq xabarlariga obuna bo'ladi.
- Kelgan har bir qo'ng'iroq haqiqiyligi tekshirilib saqlanadi — soxta so'rovlar qabul qilinmaydi.
- Bir xil qo'ng'iroq ikki marta yozilmaydi; barcha xabarlar qidириladigan jurnalда qoladi.

**Qanday ishlatiladi**
1. Modulni o'rnating — **XCall** menyusi paydo bo'ladi.
2. **XCall → Ulanish** bo'limida server manzili va API kalitni kiriting (XCall panelingizdan).
3. **Ulanish** ni bosing, keyin **Sinov yuborish** bilan aloqani tekshiring.
4. Qo'ng'iroqlar **XCall → Qo'ng'iroqlar**da, xabarlar esa **Hodisalar jurnali**da ko'rinadi.

**Talab**
XCall hisobi va serveri (kalit XCall panelidan olinadi). Bu modul xizmatga ko'prik — yakka o'zi ishlamaydi.

---

## 🇷🇺 Русский

**Что делает**
Один раз подключает Odoo к вашему серверу XCall. После этого каждый звонок вашей команды — исходящий и входящий — появляется в Odoo автоматически, вручную ничего вводить не нужно.

**Как работает**
- Для каждой компании вы указываете адрес сервера XCall и ключ.
- По кнопке «Подключить» Odoo связывается с XCall и подписывается на события звонков.
- Каждый входящий звонок проверяется на подлинность и сохраняется — поддельные запросы отклоняются.
- Один и тот же звонок не записывается дважды; все события хранятся в журнале с поиском.

**Как пользоваться**
1. Установите модуль — появится меню **XCall**.
2. В **XCall → Подключение** укажите адрес сервера и API-ключ (из панели XCall).
3. Нажмите **Подключить**, затем проверьте связь кнопкой **Отправить тест**.
4. Звонки появятся в **XCall → Звонки**, а события — в **Журнале событий**.

**Требуется**
Учётная запись и сервер XCall (ключ берётся в панели XCall). Модуль — это мост к сервису, самостоятельно не работает.

---

## 🇬🇧 English

**What it does**
Connects Odoo to your XCall server once. After that, every call your team makes or receives shows up in Odoo automatically — nothing to enter by hand.

**How it works**
- For each company you set the XCall server address and key.
- Clicking "Connect" links Odoo to XCall and subscribes to call events.
- Every incoming call is checked for authenticity before it is saved — forged requests are rejected.
- The same call is never stored twice, and all events are kept in a searchable log.

**How to use**
1. Install the module — an **XCall** menu appears.
2. In **XCall → Connection**, enter the server address and API key (from your XCall panel).
3. Click **Connect**, then verify the link with **Send Test**.
4. Calls appear under **XCall → Calls**, and events under the **Events Log**.

**Requirements**
An XCall account and server (the key comes from your XCall panel). This module is a bridge to that service and does not work on its own.
