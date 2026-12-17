import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.plot([0, 1, 2], [0.1, 0.4, 0.2])
ax.set_ylabel("mu")
fig.savefig("plot.png")
