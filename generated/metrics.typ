// Автоматически порождено tools.thesis_dsl; изменяется Python-источник.
#let metrics = json("metrics.json")
#let metric-values = json("metric-values.json")
#let metric(key, digits: none) = {
  let value = metric-values.at(key)
  if digits != none { value = calc.round(value, digits: digits) }
  str(value).replace(".", ",")
}
#let p-value(key) = {
  let p = metric-values.at(key)
  if p > 0 and p < 0.001 {
    let exponent = calc.floor(calc.log(p, base: 10))
    let mantissa = calc.round(p / calc.pow(10, exponent), digits: 2)
    [#str(mantissa).replace(".", ",") $times 10^#exponent$]
  } else { metric(key, digits: 3) }
}
