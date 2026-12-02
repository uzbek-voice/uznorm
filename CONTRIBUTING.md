# Hissa qo'shish

Rahmat! Bu loyiha ko'ngillilar yordamida rivojlanadi.

## Eng foydali yordam

* **Xato topdingizmi?** Issue oching: kirish matni, kutilgan natija va olingan natijani yozing.
* **Yangi qoida yoki istisno** (masalan, transliteratsiyadagi istisno so'zlar) — avval test yozing, keyin kod.
* **Tilshunoslar:** imlo qoidalariga oid izohlar, ayniqsa raqamlar va qo'shimchalar bo'yicha.

## Ish tartibi

1. Fork qiling va alohida branch oching.
2. O'zgarishga test qo'shing (`tests/`).
3. Tekshiring:

   ```bash
   pytest && ruff check . && ruff format --check .
   ```

4. Pull request oching va nima uchun o'zgartirganingizni qisqa yozing.

Kod izohlari va hujjatlar o'zbek tilida (lotin), identifikatorlar ingliz tilida.
