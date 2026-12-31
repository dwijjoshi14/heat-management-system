#!/usr/bin/env python3
"""Regenerate the animated simulation figure from the committed run data."""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
ROOT=pathlib.Path(__file__).resolve().parent.parent
plt.rcParams.update({"figure.facecolor":"#111318","axes.facecolor":"#111318","text.color":"#f2f2f2","axes.edgecolor":"#555","axes.labelcolor":"#f2f2f2","xtick.color":"#bbb","ytick.color":"#bbb","font.size":10})
RED="#e63946"; TEAL="#2ec4b6"; AMBER="#f4a261"; SKY="#6cb4ee"
def save(fig,update,frames,out,fps=12):
    anim=FuncAnimation(fig,update,frames=frames,interval=1000//fps)
    out.parent.mkdir(parents=True,exist_ok=True)
    anim.save(out,writer=PillowWriter(fps=fps)); print("wrote",out)
def idx(n,frames): return max(2,int(n*(frames+1)/FRAMES))
FRAMES=44

import importlib.util
spec=importlib.util.spec_from_file_location("sim",ROOT/"tools/simulate_thermal.py"); sim=importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
times,temps,readings,duties,gate,pairs,results=sim.run_simulation()
fig,(a1,a2)=plt.subplots(2,1,sharex=True,figsize=(8,3.8))
fig.suptitle(f"Closed loop thermal simulation: settled {results['settled_temperature_c_mean_last_100s']} C mean")
for ax in (a1,a2): ax.grid(alpha=.25)
a1.set(ylabel="temperature (C)",xlim=(0,max(times)),ylim=(20,72))
a2.set(xlabel="time (s)",ylabel="fan duty (%)",ylim=(-4,104))
l1,=a1.plot([],[],color=RED,lw=2); l2,=a2.plot([],[],color=SKY,lw=2)
def update(f):
    i=idx(len(times),f); l1.set_data(times[:i],temps[:i]); l2.set_data(times[:i],duties[:i]); return l1,l2
save(fig,update,FRAMES,ROOT/"docs/simulation.gif")
