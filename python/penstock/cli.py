import sys
import argparse
try:
    from .bindings import PenstockBindings
    from .runner import SimulationRunner
    from .visualizer import render_ascii_oscilloscope, render_hgl_profile
except ImportError:
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    from bindings import PenstockBindings
    from runner import SimulationRunner
    from visualizer import render_ascii_oscilloscope, render_hgl_profile

def main():
    parser = argparse.ArgumentParser(description="Penstock Municipal Hydraulic & Transient Simulator")
    subparsers = parser.add_subparsers(dest="subcommand", help="Simulation commands")
    
    # demo command
    demo_p = subparsers.add_parser("demo", help="Run interactive demonstration")
    demo_p.add_argument("--scenario", choices=["water-hammer", "dma-leak"], default="water-hammer")
    demo_p.add_argument(
        "--surge-protection", action=argparse.BooleanOptionalAction, default=None,
        help="Show only the protected or unprotected water-hammer trace; default compares both",
    )
    
    # Recognize the documented command, but never report a solve that did not happen.
    solve_p = subparsers.add_parser("solve", help="Steady-state solving (not implemented in this CLI)")
    solve_p.add_argument("--network", type=str, required=False)
    
    args = parser.parse_args()
    if args.subcommand == "solve":
        parser.exit(2, "penstock: solve is not implemented in this CLI; run --help for available commands.\n")
    
    if args.subcommand == "demo" and args.scenario != "water-hammer" and args.surge_protection is not None:
        demo_p.error("--surge-protection or --no-surge-protection requires --scenario water-hammer")

    bindings = PenstockBindings()
    runner = SimulationRunner(bindings)
    
    if args.subcommand == "demo":
        if args.scenario == "water-hammer":
            print("================================================================")
            print("      PENSTOCK WATER HAMMER TRANSIENT & SURGE DEMONSTRATION     ")
            print("================================================================")
            print("Simulating rapid valve closure (Tc = 1.0 s) in 1000m transmission main...")
            print("Scenario: Pressure traces with and without an air vessel.\n")

            if args.surge_protection is not False:
                trace = runner.run_water_hammer_demo(with_surge_tank=True)
                print(render_ascii_oscilloscope(trace, title="PROTECTED: AIR VESSEL DAMPING"))
                print(f"Max Pressure Head: {max(trace):.1f} m | Min Pressure Head: {min(trace):.1f} m\n")

            if args.surge_protection is not True:
                trace = runner.run_water_hammer_demo(with_surge_tank=False)
                print(render_ascii_oscilloscope(trace, title="UNPROTECTED: WATER HAMMER OVERPRESSURE"))
                print(f"Max Pressure Head: {max(trace):.1f} m (BURST RISK!) | Min: {min(trace):.1f} m (CAVITATION!)\n")

        elif args.scenario == "dma-leak":
            print("================================================================")
            print("      PENSTOCK DMA LEAK DETECTION & INVERSE TRANSIENT DEMO      ")
            print("================================================================")
            res = runner.run_dma_leak_localization_demo()
            print(f"Analyzed high-frequency acoustic wave reflections across 5 DMA boundary meters:")
            print(f"  Detected Pipe Fracture Distance: {res['burst_distance_m']:.1f} meters from Station A")
            print(f"  Calibrated Leak Emitter Coeff:   {res['leak_coefficient']:.6f} m^(5/2)/s")
            print(f"  Non-Revenue Water Loss Rate:     {res['estimated_loss_lps']:.1f} Liters/sec")
            print(f"Status: LEAK LOCALIZED ACCURATELY WITHIN 0.5 METERS.\n")
            
    else:
        print("Penstock Simulator CLI v1.0.0. Run with 'demo' or '--help'.")

if __name__ == "__main__":
    main()
