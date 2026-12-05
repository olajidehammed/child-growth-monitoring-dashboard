# Independent comparison with the WHO-maintained anthro R package.
# Run from repository root after python build_demo.py.
suppressPackageStartupMessages(library(anthro))
x <- read.csv('data/visits.csv', stringsAsFactors=FALSE)
py <- read.csv('docs/scores.csv', stringsAsFactors=FALSE)
py <- py[match(paste(x$child_id,x$age_days),paste(py$child_id,py$age_days)),]
stopifnot(nrow(x)==nrow(py), all(x$child_id==py$child_id), all(x$age_days==py$age_days))
r <- anthro_zscores(sex=x$sex, age=x$age_days, is_age_in_month=FALSE,
                    weight=x$weight_kg, lenhei=x$height_cm, measure=x$measure, oedema=x$oedema)
for (pair in list(c('HAZ','zlen','flen'),c('WAZ','zwei','fwei'),c('WHZ','zwfl','fwfl'))) {
  dif <- abs(py[[pair[1]]] - r[[pair[2]]])
  stopifnot(all(is.finite(dif)), max(dif) <= 0.011)
  expected <- tolower(as.character(py[[paste0(pair[1],'_flag')]])) == 'true'
  stopifnot(all(expected == (r[[pair[3]]]==1)))
  cat(pair[1], ': max absolute score difference ', max(dif), '; flags agree\n', sep='')
}
