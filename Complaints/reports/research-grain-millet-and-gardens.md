# Research: English grain, Han millet and market gardens, against the crop entries

Date of research: 2026-12-01. Web reading only, by a research agent; every figure below was read in an opened page or
PDF in that session unless it is marked not opened. The orchestrating session opened one of the citations itself
(Broadberry and others, Table 2: the rows for 1270-1279 and 1300-1309 are as quoted in section 1). Why it was asked:
Complaint 473 Updates 52 and 53. England in the model lives on `millet_kg`, an entry from Han sources that gives
several times the grain an hour of the wheat entries, and the question was which entry is out of line.

Conversions the agent used: an acre is 0.4047 hectares; the medieval Winchester bushel of wheat is taken at 22.39 kg
(Pretty 1990, footnote 1, citing Zupko, which was not opened); no source was opened for hours in a working day, so
both eight and ten are shown where days are turned into hours.

## 1. English grain about 1300

**Broadberry, Campbell, Klein, Overton and van Leeuwen, "English Economic Growth, 1270-1700", Warwick CAGE working
paper 21 (2010), Table 2**, "English mean yields per acre gross of tithes, net of seeds in bushels (10-year
averages)". URL opened:
https://warwick.ac.uk/fac/soc/economics/research/centres/cage/manage/publications/21.2010_broadberry_complete.pdf

| Decade | Wheat | Rye | Barley | Oats | Pulses |
|---|---|---|---|---|---|
| 1270-1279 | 8.54 | 13.32 | 10.47 | 6.61 | 3.81 |
| 1300-1309 | 7.99 | 10.49 | 9.63 | 6.08 | 7.23 |

**Allen, "English and Welsh Agriculture, 1300-1850: Output, Inputs, and Income" (Oxford working paper), note to
Table 5**, quoting Campbell, *English Seigniorial Agriculture* (not opened): demesne yields in bushels an acre, net of
seed, seed, gross: wheat 8.8, 2.8, 11.6; rye 8.4, 2.8, 11.2; barley 13.4, 4.2, 17.6; oats 7.4, 4.8, 12.2. URL opened:
https://ora.ox.ac.uk/objects/uuid:3212cb9a-35d9-43aa-b5c0-02e4d1e58bd0/files/ma6dba41a0121516585b3797b76025a09

**Pretty, "Sustainable Agriculture in the Middle Ages: The English Manor", Agricultural History Review 38(1), 1990,
Table 2** (fourteen Winchester manors, 1283-1349, from Titow): net yield in kilograms a hectare wheat 385, oats 300,
barley 540; seeds harvested for each sown wheat 4.0, oats 2.3, barley 3.5. URL opened:
https://julespretty.com/content/uploads/2024/06/1-Agric-Hist-Rev-1990.pdf

Converted at the medieval bushel: wheat net of seed is about 440 kg a hectare on Broadberry's 1300-1309 row and about
490 on Campbell's demesnes, against 385 measured on the Winchester manors.

Compare `wheat_kg` (data/production/40_organics.json): its net yield a cropped hectare sits at the Winchester figure
and a little under the national ones, and its four-fold return on seed is the Winchester return. The entry stands.

## 2. Labour on a hectare of English grain

**Allen (as above), Table 4**, days worked an arable acre: 12.2 in 1300. His text: "Rimpton found that 13.6 days were
worked per arable acre in 1275-1324, while Fox (1996) calculated 13.4 and 13.7 days at Pilton and Ditcheat";
"Karakacili (2004) found arable employment per arable acre varied between eight and fourteen days" (her article was
not opened). His Table 1 has about a third of the arable fallow in 1300, so a cropped acre took about half as much
again if those counts are per arable acre; the agent did not check that the studies' acres include fallow.

**Walter of Henley** (translation at https://medieval.ucdavis.edu/120D/Walter.html, opened): "an acre sown with
wheat takes three plowings"; "five men can well reap and bind two acres a day". The agent's sum of the tasks comes to
about seven man-days a cropped acre before any fallow ploughing, a floor and not a measurement.

Turned into hours a cropped hectare, Allen's figure scaled for fallow is between about 360 at eight hours a day and
about 450 at ten.

Compare `wheat_kg`'s hours a cropped hectare: at the upper end of that range. The entry stands. `wheat_hoe_kg` has
no English source (its tilling figure is the one the entry already cites, not opened).

## 3. Millet in Han China

Units: a Han shi is about twenty litres and a hundred mu about 4.6 hectares (the table "Han Measurements" in a
University of California dissertation, "Food Redistribution during China's Qin and Han Periods", citing Twitchett and
Loewe; opened at escholarship.org).

- Li Kui, through the same dissertation (citing Hsu, *Han Agriculture*, not opened): "a small farmer owning a 100 mu
  plot of land ... had an annual yield of 150 shi of unhusked grain".
- Chao Cuo (New World Encyclopedia, "Chao Cuo", opened; the Han shu itself was not): a family of five with two adult
  men could cultivate "up to 100 mou", which "produced roughly 100 shi ... of grain".
- Wikipedia, "Economy of the Han dynasty" (opened): "Eberhard estimates the average yield as being 1.0 to 1.5 shih
  per mu"; very high yields "could reach as much as 6.4 hu per mu".

No weight of a litre of millet was found; the agent applied a Qin statute's ratio for unhusked rice (about 0.73 kg a
litre), which is an assumption. With it the textual yields come to roughly 320 to 480 kg a hectare, gross of seed and
unhusked, and the very high case to about 2,000.

Labour: no source found for hours a mu or a hectare, with or without the seed drill. A bound that is arithmetic and
not a source: two adult men on a hundred mu, working every day of the year at nothing else, come to five or six times
the entry's hours a hectare.

Compare `millet_kg` (data/production/95_staple_grains.json): its yield is about two to three times the textual
figures, and nothing opened supports its hours, which the household bound suggests are several times too few. The
entry is not defensible as an average, and it out-produces English wheat an hour mainly through the hours figure.

## 4. Market gardens before chemical fertiliser

**Stanhill, "An urban agro-ecosystem: the example of nineteenth-century Paris", Agro-Ecosystems 3 (1977) 269-284**
(opened at gwern.net): about eighty tonnes of fresh vegetables a hectare a year (Table III), stable manure "from 1060
t ha-1 yr-1 for very intensive holdings ... to 340 t", "An average of 6.5 persons ... were employed per hectare" for
"300 working days, each of which averaged 16 hours", and "2.34 MJ of metabolic food energy was produced on the
holding per man-hour". This is a glass-and-hotbed system growing out-of-season salad crops, an extreme case and a
poor model for a medieval garden. No yield, labour or manure figure was found for English or medieval gardens.

Compare `vegetable_kg` (data/production/95_town_excreta_and_gardens.json): a fifth of the Paris yield a hectare with
about a third of the Paris labour a kilogram. No source found that fits the entry's own period.

## 5. Vegetables in a diet

Stanhill gives the crops' "average energy content 0.700 GJ t-1", about a twentieth of wheat's a kilogram, where
`data/world/needs.json` counts a kilogram of vegetables as a tenth of wheat. Rolls, Physiology and Behavior 97
(2009) 609-615 (opened): "people tend to eat a consistent weight of food", an observation on modern subjects and not
a ceiling. No figure was found for the share of a medieval diet that came from garden vegetables, and no daily limit
on the weight of food.

Compare the food value of `vegetable_kg` in needs.json: generous by about two against the one figure found; a cap on
how much of the food need bulky goods may supply has no sourced value yet.

## What it means for the data (the orchestrating session's reading)

- The wheat entries agree with the English evidence. England's food is cheap in the model because it does not eat
  wheat, not because wheat is wrong.
- The millet entry is the outlier, for Han as well as for anyone who borrows it: its yield is high against three
  textual figures and its hours have no source. Gating it on the seed drill keeps it from civilisations that did not
  have the drill; correcting its yield and hours for Han needs a source for the hours first.
- Vegetables are near wheat an hour and several times wheat a hectare in the model, on figures of the lowest
  confidence, and nothing found supports or corrects them for a medieval garden.
