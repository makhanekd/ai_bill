#import "ru-numbers.typ": ru-words
#import "@preview/zero:0.3.3": num, set-group
#set-group(size: 3, separator: sym.space.thin, threshold: 4)

#let invoice = json("invoice.json")
#let date = datetime.today()
#let invoice_overall_sum = invoice.jobs.map(job => job.at("price")).sum()
#let invoice_jobs_count = invoice.jobs.len()
#let ru-months = (
  "января", "февраля", "марта", "апреля", "мая", "июня",
  "июля", "августа", "сентября", "октября", "ноября", "декабря"
)

#image("logo.png", width: 40mm, height: auto)

#table(
  columns: (auto, 1fr, auto, auto),
  inset: 8pt,
  stroke: 0.1pt,
  table.cell(colspan: 2, rowspan: 2)[АО «АЛЬФА-БАНК»\
  
  Банк получателя],
  table.cell()[*БИК*],
  table.cell()[044525593],
  table.cell()[*Сч. №*],
  table.cell()[30101810200000000593],
  [*ИНН* 772705832870],
  [*ОГРНИП* 313482405700058],
  table.cell(rowspan: 2, align: bottom)[*Сч. №*],
  table.cell(rowspan: 2, align: bottom)[40802810202640002200],
  table.cell(colspan: 2)[ИП СЕДОВ АРТЁМ ВИКТОРОВИЧ\
  
  Получатель],
)

#v(1em)

#set align(left)
= #text(size: 17pt)[Счет на оплату № #invoice.number от #date.day()~#ru-months.at(date.month() - 1)~#date.year() г.]

#v(1em)


Исполнитель: ИП СЕДОВ АРТЁМ ВИКТОРОВИЧ  
ул. Юшуньская М., д. 3, кв./оф. 177, г. Москва

Заказчик: #invoice.customer.name, ИНН #invoice.customer.INN, ОГРН #invoice.customer.OGRN  
#invoice.customer.address


#v(1.5em)

#table(
  columns: (0.5fr, 2.5fr, 0.7fr, 0.8fr, 0.8fr, 1fr),
  table.cell(align: center)[№], 
  table.cell(align: center)[Название товара или услуги],
  table.cell(align: center)[Кол-во],
  table.cell(align: center)[Ед. изм.],
  table.cell(align: center)[НДС],
  table.cell(align: center)[Сумма],
  ..for (i, job) in invoice.jobs.enumerate() {
    (
      table.cell(align: center)[#(i + 1)],
      [#job.task],
      table.cell(align: center)[1],
      table.cell(align: center)[шт],
      table.cell(align: center)[без НДС],
      table.cell(align: right)[#num(job.price)]
    )
  },
  stroke: 0.5pt,
  inset: 4pt
)

#v(1em)

*Итого:* #num(invoice_overall_sum)

Всего наименований #invoice_jobs_count на сумму #num(invoice_overall_sum) рублей.

*Сумма НДС:* 0  
*Скидка:* 0%  
*С учетом скидки:* #num(invoice_overall_sum)

#v(1em)

*Всего к оплате:* #num(invoice_overall_sum)  
*#ru-words(invoice_overall_sum) рублей, 00 копеек*
