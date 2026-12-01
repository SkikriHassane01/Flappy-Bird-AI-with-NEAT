# Flappy Bird AI with NEAT

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![NEAT-Python](https://img.shields.io/badge/NEAT--Python-1.0.0-10B981)](https://neat-python.readthedocs.io/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6.1-A8C0E8)](https://www.pygame.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-C5A880)](LICENSE)

Autonomous Flappy Bird agent evolved via **NEAT (NeuroEvolution of Augmenting Topologies)**. Starting from minimal neural networks, populations of birds evolve both synaptic weights and hidden-layer topology across generations until agents master the game physics and persist the champion genome to `best_bird.pkl`.

<p align="center">
  <img src="assets/demo.gif" alt="NEAT Flappy Bird AI Evolution Demo" width="720" />
</p>

---

## How NEAT Solves Flappy Bird

Each bird in the generation is driven by its own feedforward neural network (`tanh` activation) that continuously evaluates three spatial sensors relative to the closest upcoming pipe:

| Component | Specification |
|---|---|
| **Inputs (3)** | `bird_y`, `|bird_y - top_pipe_y|`, `|bird_y - bottom_pipe_y|` |
| **Output (1)** | `tanh(z) > 0.5` triggers `bird.jump()` |
| **Fitness Shaping** | `+0.1` per survival frame · `+5.0` per pipe cleared · `-1.0` on collision |
| **Speciation** | Compatibility threshold `3.0`, elitism `2`, population `10` (configurable in `utils/config-feedforward.txt`) |
| **Checkpoint** | Automatically saves winning `(genome, config)` to `best_bird.pkl` |

---

## Quick Start

```bash
git clone https://github.com/SkikriHassane01/Flappy-Bird-AI-with-NEAT.git
cd Flappy-Bird-AI-with-NEAT

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Train a New Population
```bash
python ai_bird_main.py --generations 50 --target-score 30
```

### Replay the Saved Champion (`best_bird.pkl`)
```bash
python ai_bird_main.py --play-best --model best_bird.pkl
```

### Play Manually
```bash
python main.py
```

### CLI Options
| Flag | Default | Description |
|---|---|---|
| `--generations` | `50` | Maximum NEAT generations to evolve |
| `--target-score` | `30` | Pipe score threshold for early stopping |
| `--play-best` | `False` | Run inference using the saved champion checkpoint |
| `--model` | `best_bird.pkl` | Path to save/load the winning genome |
| `--no-sensors` | `False` | Hide live neural sensor rays drawn to the next pipe |
| `--headless` | `False` | Run with `SDL_VIDEODRIVER=dummy` for headless servers |

---

## Project Structure

```text
Flappy-Bird-AI-with-NEAT/
├── ai_bird_main.py            # NEAT training loop, telemetry HUD & champion replay CLI
├── main.py                    # Human-playable Flappy Bird mode
├── best_bird.pkl              # Pre-trained winning genome checkpoint
├── objects/
│   ├── bird.py                # Gravity kinematics, tilt, wing animation & pixel masks
│   ├── pipe.py                # Randomized pipe pairs & pixel-perfect mask collisions
│   └── base.py                # Seamless scrolling ground
├── utils/
│   ├── config-feedforward.txt # NEAT hyperparameters (speciation, mutation, activation)
│   ├── assets.py              # Path-safe 2x sprite loader
│   └── settings.py            # Window dimensions, physics constants & HUD fonts
├── assets/demo.gif            # Live training & neural topology preview
└── tests/                     # Interactive physics & collision verification scripts
```

---

## License

MIT License — see [LICENSE](LICENSE).
