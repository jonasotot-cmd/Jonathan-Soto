# Egna val för varje figur: fjällstorlek, mönster, veck och färger
import numpy as np
from sorter import FIG, SORT

def hero_mal(k, f, Q, P, N, c, B):
    n = k['N'][f]; br = B.steg(.15, .3, c[:, 0] / (c[:, 2] + 1e-6) * .06) # bara på det bruna
    ry = np.clip(-Q[:, 2] * .9 + .25 + .35 * n[:, 1], 0, 1); mork = B.steg(.25, 1., ry); c = B.mix(c, c * [.62, .56, .55], mork * .62)
    z = np.abs(Q[:, 0]) * 1.1 - Q[:, 2] * 2.6 + Q[:, 1] * 1.7 + .5 * B.brus(Q, 2.4, 2); rand = B.steg(.35, .75, np.cos(z * 4.4)) * B.steg(.06, -.2, Q[:, 2] - .12) * B.steg(.35, .5, np.abs(Q[:, 0]) + (Q[:, 2] < -.5) * .6); c = B.mix(c, c * [.5, .42, .42], rand * .72)
    fr = B.steg(.34, .46, B.brus(Q, 9., 1)) * B.steg(.5, .8, Q[:, 2]) * B.steg(1.78, 1.9, Q[:, 1]) * B.steg(2.1, 1.98, Q[:, 1]); return B.mix(c, c * [.62, .52, .5], fr * .55)
FIG['hero'] = dict(S=1536, cell=.03, fjall=.052, mal=hero_mal, plat=.125, amp=.2, ton=.18,
    radie=lambda p: 1 + .25 * (p[:, 2] < -.2) - .22 * (p[:, 1] < .3) - .2 * ((np.abs(p[:, 0]) > .5) & (p[:, 1] < 1.15) & (p[:, 2] > .3)),
    veck=[([0, 1.42, .3], [0, 1, .25], 3, .075), ([-.5, 1.1, .38], [-.5, -.7, .7], 3, .05), ([.5, 1.1, .38], [.5, -.7, .7], 3, .05), ([-.39, .3, .06], [0, 1, 0], 3, .055), ([.39, .3, .06], [0, 1, 0], 3, .055), ([0, .72, -.62], [0, -.4, -1], 3, .07)])
