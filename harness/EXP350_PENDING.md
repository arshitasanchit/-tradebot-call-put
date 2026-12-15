exp350 PENDING RUNS (pause se bache):
  x350_tsinvert  {"yfts_min": 1.00}
  x350_vrcalm    {"yfvr_max": 7.5}
  x350_vrspike   {"yfvr_min": 7.5}
  x350_skewlow   {"yfskew_max": 130.0}
  x350_skewhigh  {"yfskew_min": 145.0}
COMPLETED (base 10y +26,264.13):
  x350_tscalm90   {"yfts_max": 0.90}  net +8,061.62   dd -786.96  REFUTED (-18,202)
  x350_tscalm95   {"yfts_max": 0.95}  net +20,576.66  dd -944.69  REFUTED (-5,687)
  x350_tsstress95 {"yfts_min": 0.95}  net +5,137.17   dd -664.01  REFUTED (-21,127)
RESUME CMD (naya session, /tmp restore ke baad):
  python3 harness/exp338_driver.py <tag> '<ov-json>'
