import cProfile, pstats

pr = cProfile.Profile()
pr.enable()

import benchmark

pr.disable()

stats = pstats.Stats(pr).sort_stats('tottime')
stats.print_stats(20)