#
# mass-bungee (spring-damper) simulation
# allows entering bungee force vs displacement data
# uses interpolation in simulation 
#
# ME 144L lab, updated Spring 2026
#
import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d

def main():
	plt.close('all')
    # define system parameters
	g = 9.81  # gravitational acceleration, m/s^2
	m = 0.310 # this is the mass attached, kg
	L_bungee = 9/39.37 # max bungee length (not stressed), m

	# define the force-displacement curve for bungee
	# this is to be measured in lab - use your own data
	xin = [0,0.197,0.354,0.433,1.063,1.457,2.598,4.409,10.236] # stretch, inches
	# convert from inches to meters
	xa = [xc/39.37 for xc in xin]
	# applied masses in grams
	ma = [0,100,150,200,250,300,400,500,1000] # force in grams
	# convert from grams to Newtons
	Fa = [Ft*g/1000 for Ft in ma]

	# define the bungee nonlinear spring model using interp1d()
	Fk_bungee = interp1d(xa, Fa, kind='cubic')
	# now to get Fk_bungee at x, just say Fk_bungee(x)
	# assume some linear damping in bungee as well

	b1 = 0.4 # linear damping in bungee, parallel to stiffness, units of N*s/m

	# simulation
	dt, t0, tf = 0.001, 0.0, 5
	N = math.floor((tf-t0)/dt)
	# Setting initial conditions
	# vm = mass velocity, xk = bungee stretch, xm = mass position
	#
	# There are several cases that correspond to different experiments
	# you might conduct in the lab
	#
	# vm = mass velocity
	# For all cases, set vm0 = 0, 
	# implies releasing from rest
	vm0 = 0 
	#
	# xk = deflection of the bungee about the unstressed condition
	# For setting the initial deflection, there can be three cases:
	#
	# Case 1: release the mass when the bungee cord at full length but
	# unstressed (call this 'taut' with no stress)
	# xk0 = 0
	# In this case, the mass will settle down to an equilibrium position,
	# bouncing up and down but never causing the bungee to go 'slack'.
	#
	# Case 2: if you pull the mass down and release it from an arbitrary
	# position, xk0>0 (stretch), the mass will bounce around depending on xk0.
	# It may bounce too much depending on xk0, going up past where the bungee
	# cord will go 'slack'. It may be messy, but the simulation will show this
	# bouncy behavior. If you pull it down far enough, the simulation
	# will show the acceleration go to 'free fall', so the acceleration will be
	# constant at 1g. It will look 'flat' until the mass comes down and the
	# bungee cord goes 'taut' again and stretches. You may see several cycles. 
	# Try it.
	#
	# Case 3: you can let the bungee cord settle to a point where xk>0 
	# and the mass is at rest. This is the equilibrium position.
	# If you pull the mass down slightly and let it bounce with small motion
	# about the equilibrium then the system should behave like a 
	# linear mass-spring-damper system.
	# To simulate this case, you need to first find the equilibrium stretch, call it
	# xke. This can be found by running Case 1 and find the value of xk when the
	# mass comes to rest.
	# Then, make xk0 equal to xke + (small deflection)
	# Keep the small deflection to about 0.25 to 0.5 inches at the most for the
	# small bungees we use in the ME 144L lab

	# Set the value of xk0 for your case of interest below.
	# you could create a case structure here if you like

	xk0 = 0			# Case 1
	# xk0 = 0.2 		# Case 2
	# xke = 0.1467502905 # equilibrium stretch, found from Case 1
	# xk0 = xke + 0.25/39.37  # Case 3, with 0.25 inch deflection from xke

	# Now set the mass initial position, note that it is the sum of xk0 and the
	# full bunge length:
	xm0 = xk0 + L_bungee # position relative to load cell

	# Create the initial condition vector
	x0 = np.array([vm0, xm0, xk0])
	t = np.linspace(0, tf, N)
	sol = rk4fixed(bungee, x0, t, args=(m, Fk_bungee, g, b1, L_bungee))
	# compute outputs
	vm = sol[:,0]
	xm = sol[:,1]
	xk = sol[:,2]
	Fkbungee = np.zeros(len(t))
	am = np.zeros(len(t))
	for i in range(len(t)):
		_, y = bungee(sol[i,:], t[i], m, Fk_bungee, g, b1,L_bungee)
		Fkbungee[i] = y[0]
		am[i] = y[1]/g

	fig, (ax1, ax2, ax3, ax4) = plt.subplots(4)
	fig.suptitle('Bungee simulation')
	ax1.plot(t, am, label='am')
	ax1.legend(loc="upper right")
	ax2.plot(t, -xm, label='xm') 
	# note sign flip so it negative down
	ax2.legend(loc="upper right")
	ax3.plot(t, -xk, label='xk')
	ax3.legend(loc="upper right")
	ax4.plot(t, Fkbungee, label='Fkbungee')
	ax4.legend(loc="upper right")
	plt.xlabel('Time (sec)')
	plt.grid()
	plt.show()

	dis = np.linspace(xa[0], xa[-1],100)
	Fk_bungee_plot = Fk_bungee(dis)

	plt.figure()
	plt.plot(dis, Fk_bungee_plot,label='interpolation')
	plt.plot(xa, Fa, 'or', label='measurements')
	plt.legend()
	plt.grid()
	plt.xlabel('dispalcement [m]')
	plt.ylabel('Force [N]')
	plt.title('Bungee Force vs Displacement')
	plt.show()

# Define some of the subroutines

# define the system ODEs
def bungee(x, t, m, Fk_bungee, g, b1, L_bungee):
	vm, xm, xk = x[0], x[1], x[2]
	# xm is mass position relative to unstretched bungee
	# xk is bungee stretch
	# Fk_bungee() must be defined using interp1d()
	# from the scipy.interpolate package
	if xk > 0.0:
		# bungee is stretching
		if xk>L_bungee:
			# bungee hits max length
			Fkbungee = Fk_bungee(L_bungee)
		else:
			Fkbungee = Fk_bungee(xk)

		Fb = b1*vm # linear bungee damping
		
	else:
		# if xk<0, bungee is 'slack', so no force in bungee
		# due to combined stiffness and damping effects
		Fkbungee = 0.0
		Fb = 0.0

	vk = vm
	vmdot = (-Fkbungee - Fb + m*g)/m
	xmdot = vm
	xkdot = vk

	# specify outputs
	y = np.array([Fkbungee, vmdot])

	return np.array([vmdot, xmdot, xkdot]), y

	# This is a fixed-step, 4th order Runge-Kutta
# Never have to change this routine
def rk4fixed(f, x0, t, args=()):
    import numpy
    n = len(t)
    x = numpy.zeros((n, len(x0)))
    x[0] = x0
    for i in range(n - 1):
        h = t[i+1] - t[i]
        k1, _ = f(x[i], t[i], *args)
        k2, _ = f(x[i] + k1 * h / 2., t[i] + h / 2., *args)
        k3, _ = f(x[i] + k2 * h / 2., t[i] + h / 2., *args)
        k4, _ = f(x[i] + k3 * h, t[i] + h, *args)
        x[i+1] = x[i] + (h / 6.) * (k1 + 2*k2 + 2*k3 + k4)
    return x

main()
