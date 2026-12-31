const TEXT = {
en: {
  title: "SMS spam filter", head: "Spam or a friend?", write: "SMS in English", check: "Check", own: "Write", next: "Next SMS", inbox: "Inbox", bin: "Spam", spam: "SPAM!", good: "OK, keep it",
  true: "Right, people said the same.", missed: "Mistake: this was spam.", wrong: "Mistake: a normal SMS.",
  line: "A small GRU network, tested on {test} messages: catches {caught}% of spam, {false:1}% of normal messages go to spam by mistake. Simple rule: {base_caught}% and {base_false:1}%.",
  notes: [
    ["The problem", "<p>Send prizes and paid numbers to the bin, but never lose a message from a friend. A missed spam is a small trouble. A lost message is a big one. So I set the filter to be careful.</p>"],
    ["Data", "<p><a href='https://archive.ics.uci.edu/dataset/228/sms+spam+collection'>SMS Spam Collection</a>, Almeida and Gómez Hidalgo, UCI, licence CC BY 4.0. Real English messages of the 2000s, from Britain and Singapore. That is why the page is an old phone.</p><p>The same spam repeats many times in the file. I kept one copy of each, or the test would be too easy. {train} messages for training, {test} for the test, {test_spam} of them spam.</p>"],
    ["How it works", "<p>A GRU is a network with a small memory. It reads the message word by word, forwards and backwards, and keeps the strongest sign of spam. Every number is replaced by its length: “a number of 11 digits” says more than the number itself.</p><p>The dark words: I hide each word in turn and see how much the answer falls.</p><p>The whole model is {kb} KB.</p>"],
    ["Results", "<table><tr><th>On {test} messages</th><th>Spam caught</th><th>Normal lost</th></tr><tr><td>Rule: bait word + long number</td><td>{base_caught:1}%</td><td>{base_false:1}%</td></tr><tr><td>Naive Bayes, counting words</td><td>{bayes_caught:1}%</td><td>{bayes_false:1}%</td></tr><tr><td>GRU</td><td>{caught:1}%</td><td>{false:1}%</td></tr></table><p>In numbers: {missed} spam messages got through and {wrong} normal ones were lost. The old Naive Bayes is very close. With {test_spam} spam messages in the test, a difference of two or three is mostly luck.</p>"],
    ["Mistakes and limits", "<ul><li>It misses spam that looks like a polite letter: a flower shop, a joke for money.</li><li>Very short normal messages can be called spam: there is nothing to read.</li><li>The data is about twenty years old. It has never seen links to fake banks or messages about parcels.</li><li>Only English. Your text is not stored.</li></ul>"],
  ],
},
ru: {
  title: "Фильтр SMS-спама", head: "Спам или друг?", write: "SMS на английском", check: "Проверить", own: "Написать", next: "Ещё SMS", inbox: "Входящие", bin: "Спам", spam: "СПАМ!", good: "Нормальное",
  true: "Верно, люди сказали так же.", missed: "Ошибка: это был спам.", wrong: "Ошибка: обычное SMS.",
  line: "Маленькая сеть GRU, проверка на {test} сообщениях: ловит {caught}% спама, {false:1}% обычных по ошибке попадают в спам. Простое правило: {base_caught}% и {base_false:1}%.",
  notes: [
    ["Задача", "<p>Отправить призы и платные номера в корзину, но не потерять письмо друга. Пропущенный спам — мелочь. Потерянное сообщение — беда. Поэтому фильтр настроен осторожно.</p>"],
    ["Данные", "<p><a href='https://archive.ics.uci.edu/dataset/228/sms+spam+collection'>SMS Spam Collection</a>, Almeida и Gómez Hidalgo, UCI, лицензия CC BY 4.0. Настоящие английские SMS 2000-х из Британии и Сингапура. Поэтому страница — старый телефон.</p><p>Один и тот же спам повторяется в файле много раз. Я оставил по одной копии, иначе проверка была бы слишком лёгкой. Для обучения {train}, для проверки {test}, из них спама {test_spam}.</p>"],
    ["Как это работает", "<p>GRU — сеть с маленькой памятью. Она читает сообщение слово за словом, вперёд и назад, и запоминает самый сильный признак спама. Каждое число заменяется его длиной: «число из 11 цифр» говорит больше, чем само число.</p><p>Тёмные слова: я по очереди прячу каждое слово и смотрю, насколько упал ответ.</p><p>Вся модель — {kb} КБ.</p>"],
    ["Результаты", "<table><tr><th>На {test} сообщениях</th><th>Поймано спама</th><th>Потеряно обычных</th></tr><tr><td>Правило: приманка + длинный номер</td><td>{base_caught:1}%</td><td>{base_false:1}%</td></tr><tr><td>Наивный Байес, подсчёт слов</td><td>{bayes_caught:1}%</td><td>{bayes_false:1}%</td></tr><tr><td>GRU</td><td>{caught:1}%</td><td>{false:1}%</td></tr></table><p>В штуках: прошло {missed} спам-сообщений, потеряно {wrong} обычных. Старый наивный Байес совсем рядом. Спама в проверке всего {test_spam}, так что разница в два-три сообщения — это почти удача.</p>"],
    ["Ошибки и границы", "<ul><li>Пропускает спам, похожий на вежливое письмо: цветочный магазин, платная шутка.</li><li>Очень короткое обычное SMS может назвать спамом: читать там нечего.</li><li>Данным около двадцати лет. Ссылок на поддельные банки и писем о посылках модель не видела.</li><li>Только английский. Ваш текст не хранится.</li></ul>"],
  ],
},
uz: {
  title: "SMS spam filtri", head: "Spammi yoki do'stmi?", write: "Inglizcha SMS", check: "Tekshir", own: "Yozish", next: "Yana SMS", inbox: "Kelganlar", bin: "Spam", spam: "SPAM!", good: "Oddiy SMS",
  true: "To'g'ri, odamlar ham shunday degan.", missed: "Xato: bu spam edi.", wrong: "Xato: bu oddiy SMS edi.",
  line: "Kichik GRU tarmog'i, {test} ta xabarda sinaldi: spamning {caught}% ini tutadi, oddiy xabarning {false:1}% i adashib spamga tushadi. Oddiy qoida: {base_caught}% va {base_false:1}%.",
  notes: [
    ["Muammo", "<p>Yutuq va pullik raqamlarni savatga tashlash, lekin do'stning xabarini yo'qotmaslik. O'tib ketgan spam — kichik noqulaylik. Yo'qolgan xabar — katta. Shuning uchun filtrni ehtiyotkor qildim.</p>"],
    ["Ma'lumot", "<p><a href='https://archive.ics.uci.edu/dataset/228/sms+spam+collection'>SMS Spam Collection</a>, Almeida va Gómez Hidalgo, UCI, litsenziya CC BY 4.0. 2000-yillardagi haqiqiy inglizcha SMS'lar, Britaniya va Singapurdan. Shuning uchun sahifa eski telefon ko'rinishida.</p><p>Faylda bitta spam ko'p marta takrorlanadi. Har biridan bitta nusxa qoldirdim, aks holda sinov juda oson bo'lardi. O'rgatishga {train} ta, sinovga {test} ta, ulardan {test_spam} tasi spam.</p>"],
    ["Qanday ishlaydi", "<p>GRU — kichik xotirasi bor tarmoq. U xabarni so'zma-so'z, oldinga va orqaga o'qib, spamning eng kuchli belgisini eslab qoladi. Har bir son uzunligiga almashtiriladi: «11 xonali son» sonning o'zidan ko'proq narsa aytadi.</p><p>Qora so'zlar: har bir so'zni navbat bilan yashirib, javob qancha pasayishini ko'raman.</p><p>Butun model — {kb} KB.</p>"],
    ["Natija", "<table><tr><th>{test} ta xabarda</th><th>Tutilgan spam</th><th>Yo'qolgan oddiy</th></tr><tr><td>Qoida: xo'rak so'z + uzun raqam</td><td>{base_caught:1}%</td><td>{base_false:1}%</td></tr><tr><td>Naive Bayes, so'z sanash</td><td>{bayes_caught:1}%</td><td>{bayes_false:1}%</td></tr><tr><td>GRU</td><td>{caught:1}%</td><td>{false:1}%</td></tr></table><p>Donasiga: {missed} ta spam o'tib ketdi, {wrong} ta oddiy xabar yo'qoldi. Eski Naive Bayes juda yaqin. Sinovda atigi {test_spam} ta spam bor, shuning uchun ikki-uch xabarlik farq deyarli omad.</p>"],
    ["Xatolar va chegaralar", "<ul><li>Odobli xatga o'xshagan spamni o'tkazib yuboradi: gul do'koni, pullik hazil.</li><li>Juda qisqa oddiy SMS'ni spam deyishi mumkin: o'qiydigan narsa yo'q.</li><li>Ma'lumot taxminan yigirma yillik. Soxta bank havolasi yoki posilka haqidagi xabarni u ko'rmagan.</li><li>Faqat inglizcha. Matningiz saqlanmaydi.</li></ul>"],
  ],
},
};
