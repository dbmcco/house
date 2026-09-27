import sys
import os

# Add current directory to PYTHONPATH so we can find core and energy modules
sys.path.append(os.getcwd())

from energy.src.agent import EnergyController
from energy.src.simulator import EnergySimulator

def main():
    print("--- Starting Full Energy Ecosystem Simulation ---")
    
    # Initialize the Controller (the listener)
    controller = EnergyController()
    
    # Initialize and run the Simulator (the producer)
    sim = EnergySimulator()
    sim.run(iterations=10, interval=0.5)

    print("--- Simulation Finished ---")

if __name__ == "__main__":
    main()
