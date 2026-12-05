bug ideas

- ordinal(): drop the 11/12/13 check -> 11st, 12nd, 13rd
- naturalsize(): remove the round-up fix -> 999999 gives "1000.0 kB" not "1.0 MB"
- naturalday(): swap the 1 / -1 branches, tomorrow becomes yesterday
- natural_list(): [:-1] -> [:-2], drops an item when 3+ (2 items still fine)
