# River datums for the 1885 / 1900 / 1922 depth surfaces (2026-12-01)

## What each survey measures from
- **1885 Coast Survey chart** (Columbia River Sheet 6, issued 1888): its "Soundings" note says depths
  "show the depth at the mean of the lowest low waters", and "the tides average less than half a foot".
  Hill heights are measured from "ordinary High water".
- **1900 Corps sheet 1** (House Doc. 673): soundings "show the depth at low water". The report's text only
  says "low water", "zero stage" and "feet above datum"; it never defines the zero. That zero is the Corps'
  Portland gauge zero (Morrison Street). Nothing in the report says so outright; I'm inferring it from usage.

## Modern ties
- **Portland gauge zero** (Portland River Datum, Morrison Bridge): 1.55 ft NGVD29 (EPA Portland Harbor RI;
  USACE harbor package). USGS 2020 gives 1.48 ft NGVD29 = 4.96 ft NAVD88 after adjustment.
- **Columbia River Datum** (USACE, 1912): 1.82 ft NGVD29 at Portland, later 1.77 ft NGVD29 = 5.22 ft NAVD88.
  It sits about 0.3 ft above the Portland gauge zero.
- NGVD29 to NAVD88 at the Morrison Bridge is about +3.48 ft. City datum = NAVD88 − 2.10 ft.
- So the Portland gauge zero is about 5.0 ft NAVD88, or about 2.9 ft on the city datum.

## The 1885 vs 1900 offset
- Not settled. The Coast Survey's "mean of the lowest low waters" at Portland is the average of the season's
  lowest stages. That is the same idea as the Corps' low-water zero, but no source ties the two together.
  The plane is very likely within a foot or so, and almost certainly not 3 ft apart.
- So most of the ~3 ft shallower reading in 1900 below Albina is probably not a datum effect. It is either
  real shoaling or a bias from the thin 1885 surface (210 soundings). The harbor (Steel Bridge to Albina)
  shows almost no change, which argues against a constant datum shift: a datum shift would move every
  reach by the same amount.

## Bonus: the 1894 flood level
- Lewis & Dryden's "33 feet above low water mark" is the crest usually cited as 33.0 ft on the Portland
  gauge (7 June 1894).
- 33 + 1.55 = 34.6 ft NGVD29, which is about 38.0 ft NAVD88, or about 35.9 ft on the city datum.
  That figure could go into level_ft_city for the 1894 flood in historic_hydrography.gpkg.

Sources: EPA Portland Harbor RI/FS (2016) https://semspub.epa.gov/work/10/100007094.pdf ; USGS OFR 2020-1138
https://pubs.usgs.gov/of/2020/1138/ofr20201138.pdf ; USACE Portland-Vancouver Harbor Information Package
https://www.nwd-wc.usace.army.mil/nwp/wm/reports/Portland-Vancouver_Harbor_Info.pdf ; Port of Portland memo
http://cdn.portofportland.com/pdfs/Prj_Wst_Hydn_IS_Stdy_NRA_Memo.pdf

## 1895 Corps survey, Upper Willamette (House Doc. 260, 54th Congress 1st session; 2026-12-01)
- The report prints only the index map (Eugene to Portland, J. H. Cunningham under Maj. James C. Post, 1894-95,
  dated 3 Feb 1896; saved as qgis/pop1922-trace/usace-1895/hd260_index_map.jp2). The 15 survey sheets
  (1 in = 1,000 ft, special localities at 1 in = 500 ft) were sent to the Chief of Engineers and were NOT printed.
  Sheet 15 is the Portland end, sheet 14 runs Milwaukie to Oregon City. The likely homes for the originals are
  NARA RG 77 (Civil Works Map File) and the Portland District. OHS holds photographs of them, per the city's
  1888/1895 layer metadata.
- Table No. 1 gives low-water elevations up the river on the Portland (Stark Street) gauge datum. Low water in
  October 1895 was -0.50 on the Stark Street gauge. Low water below the falls at Oregon City was about 5.6 ft on
  that datum (the Clackamas Rapids drop about 5.1 ft over half a mile at low water).
  Converting: about 5.6 + 1.55 = 7.2 ft NGVD29, or about 10.6 ft NAVD88. A modern "about 6 ft" for ordinary low
  water below the falls therefore fits NGVD29 better than NAVD88, with 1895 being an extreme low-water year.
- The same table gives 33.5 ft between low and high water at Portland, which is the June 1894 flood.

## The 1922 Port sheets' "U.S.G.S. datum" (pinned 2026-12-02)
- City of Portland datum history (portlandoregon.gov/transportation/article/159849, now redirecting to the PBOT land
  survey page): City datum = USGS datum + 2.45 ft under the 1896 and 1914 ordinances; = NGVD29 + 1.375 from 1932.
  PBOT conversion table: City + 2.10 = NAVD88 (approximate).
- **PBOT vertical datum table (portland.gov/transportation/engineering/land-survey, read 2026-12-17; author):** from City of Portland datum (COP): -1.375 = USC&GS 1947 and NGVD29/27 (approx.), +2.10 = NAVD88 (approx.), **-2.92 = Morrison Bridge Weather Gage**, **-3.22 = Stark St & Vancouver US Engineering Gage**. So the Stark St gauge zero = COP 3.22 = NGVD29 1.85 = NAVD88 ~5.32; the Morrison Bridge zero = COP 2.92 = NGVD29 1.55 (matches the EPA/USACE value above). The Stark St/Vancouver zero (1.85 NGVD29) is effectively the Columbia River Datum (1.82); whether the 1883-1895 Stark Street gauge had that zero or the Morrison one is the open ±0.3 ft.
- So a 1922 USGS height + 4.55 = NAVD88 (+2.45 = City). The 1922 USGS zero sat ~1.07 ft above NGVD29.
- Check: Lewis & Wiley's 1909 fill grade "el. 34 City" = 31.55 USGS, matching the Port's +32 fill line.
- The Port's 3.6 ft water line = 8.15 ft NAVD88 = 6.05 ft City; the +32 fill line = 36.55 NAVD88 = 34.45 City.
- Caveat: an ERDC history (Bondurant 2019) reports a +1.98 ft USGS correction of 1899 that the city did not adopt;
  the city's own 2.45 is used here.
