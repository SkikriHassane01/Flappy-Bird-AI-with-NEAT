"""Train or replay an autonomous Flappy Bird AI using NEAT."""
from __future__ import annotations

import argparse
import os
import pickle
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import neat
import pygame

from objects.base import Base
from objects.bird import Bird
from objects.pipe import Pipe
from utils import assets as asset
from utils import settings as cfg

GEN = 0
WINNER_GENOME = None
TARGET_SCORE = 30
DRAW_SENSORS = True


def draw_window(
    win: pygame.Surface,
    birds: List[Bird],
    pipes: List[Pipe],
    base: Base,
    score: int,
    gen: int,
    pipe_index: int = 0,
    best_fitness: float = 0.0,
) -> None:
    """Render game world, optional NEAT sensor rays, and live telemetry HUD."""
    win.blit(asset.BG_IMG, (0, 0))
    for pipe in pipes:
        pipe.draw(win)

    base.draw(win)

    # Visualize the 3 neural network input distances for the leading bird
    if DRAW_SENSORS and birds and pipes:
        lead = birds[0]
        target = pipes[pipe_index]
        bird_center = (
            int(lead.x + lead.img.get_width() / 2),
            int(lead.y + lead.img.get_height() / 2),
        )
        pipe_x = int(target.x + target.PIPE_TOP.get_width() / 2)
        pygame.draw.line(win, (168, 192, 232), bird_center, (pipe_x, int(target.height)), 2)
        pygame.draw.line(win, (197, 168, 128), bird_center, (pipe_x, int(target.bottom)), 2)

    for bird in birds:
        bird.draw(win)

    score_text = cfg.STATE_FONT.render(f"Score: {score}", True, (255, 255, 255))
    win.blit(score_text, (cfg.WIN_WIDTH - 14 - score_text.get_width(), 12))

    gen_text = cfg.STATE_FONT.render(f"Gen: {gen}", True, (255, 255, 255))
    win.blit(gen_text, (14, 12))

    alive_text = cfg.HUD_FONT.render(
        f"Alive: {len(birds)}  |  Fitness: {best_fitness:.1f}", True, (240, 240, 240)
    )
    win.blit(alive_text, (14, 62))

    pygame.display.update()


def eval_genomes(genomes: List[Tuple[int, neat.DefaultGenome]], config: neat.Config) -> None:
    """Evaluate one generation of NEAT genomes inside the Flappy Bird loop."""
    global GEN, WINNER_GENOME
    GEN += 1

    nets: List[neat.nn.FeedForwardNetwork] = []
    ge: List[neat.DefaultGenome] = []
    birds: List[Bird] = []

    for _, genome in genomes:
        nets.append(neat.nn.FeedForwardNetwork.create(genome, config))
        birds.append(Bird(230, 350))
        genome.fitness = 0.0
        ge.append(genome)

    base = Base(cfg.FLOOR_Y)
    pipes = [Pipe(600)]
    win = pygame.display.set_mode((cfg.WIN_WIDTH, cfg.WIN_HEIGHT))
    pygame.display.set_caption("Flappy Bird AI — NEAT Evolution")
    clock = pygame.time.Clock()
    score = 0

    running = True
    while running and birds:
        clock.tick(cfg.FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

        # Select the closest upcoming pipe
        pipe_index = 0
        if len(pipes) > 1 and birds[0].x > pipes[0].x + pipes[0].PIPE_TOP.get_width():
            pipe_index = 1

        # Move birds and run feedforward inference
        for idx, bird in enumerate(birds):
            bird.move()
            ge[idx].fitness += 0.1
            inputs = (
                bird.y,
                abs(bird.y - pipes[pipe_index].height),
                abs(bird.y - pipes[pipe_index].bottom),
            )
            output = nets[idx].activate(inputs)
            if output[0] > 0.5:
                bird.jump()

        base.move()

        # Pipe movement and collision detection (reverse iteration avoids index skip bug)
        add_pipe = False
        rem: List[Pipe] = []
        for pipe in pipes:
            pipe.move()
            for idx in range(len(birds) - 1, -1, -1):
                bird = birds[idx]
                if pipe.collide(bird):
                    ge[idx].fitness -= 1.0
                    birds.pop(idx)
                    nets.pop(idx)
                    ge.pop(idx)
                elif not pipe.passed and pipe.x < bird.x:
                    pipe.passed = True
                    add_pipe = True

            if pipe.x + pipe.PIPE_TOP.get_width() < 0:
                rem.append(pipe)

        if add_pipe:
            score += 1
            for genome in ge:
                genome.fitness += 5.0
            pipes.append(Pipe(600))

            if score >= TARGET_SCORE and ge:
                print(f"Target score ({TARGET_SCORE}) reached in generation {GEN}!")
                WINNER_GENOME = max(ge, key=lambda g: g.fitness)
                running = False
                break

        for r in rem:
            pipes.remove(r)

        # Remove birds that hit the ground or fly above the ceiling (reverse iteration)
        for idx in range(len(birds) - 1, -1, -1):
            bird = birds[idx]
            if bird.y + bird.img.get_height() >= cfg.FLOOR_Y or bird.y < 0:
                birds.pop(idx)
                nets.pop(idx)
                ge.pop(idx)

        best_fit = max((g.fitness for g in ge), default=0.0)
        draw_window(win, birds, pipes, base, score, GEN, pipe_index, best_fit)

    if WINNER_GENOME is not None:
        raise StopIteration


def play_best(model_path: Path) -> None:
    """Load a saved champion genome from disk and watch it play."""
    if not model_path.exists():
        raise FileNotFoundError(f"Saved model not found: {model_path}")

    with model_path.open("rb") as f:
        winner, config = pickle.load(f)

    net = neat.nn.FeedForwardNetwork.create(winner, config)
    bird = Bird(230, 350)
    base = Base(cfg.FLOOR_Y)
    pipes = [Pipe(600)]
    win = pygame.display.set_mode((cfg.WIN_WIDTH, cfg.WIN_HEIGHT))
    pygame.display.set_caption("Flappy Bird AI — Saved Champion")
    clock = pygame.time.Clock()
    score = 0

    running = True
    while running:
        clock.tick(cfg.FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        pipe_index = 1 if len(pipes) > 1 and bird.x > pipes[0].x + pipes[0].PIPE_TOP.get_width() else 0
        bird.move()
        output = net.activate(
            (bird.y, abs(bird.y - pipes[pipe_index].height), abs(bird.y - pipes[pipe_index].bottom))
        )
        if output[0] > 0.5:
            bird.jump()

        base.move()
        add_pipe = False
        rem: List[Pipe] = []
        for pipe in pipes:
            pipe.move()
            if pipe.collide(bird):
                running = False
            if not pipe.passed and pipe.x < bird.x:
                pipe.passed = True
                add_pipe = True
            if pipe.x + pipe.PIPE_TOP.get_width() < 0:
                rem.append(pipe)

        if add_pipe:
            score += 1
            pipes.append(Pipe(600))
        for r in rem:
            pipes.remove(r)

        if bird.y + bird.img.get_height() >= cfg.FLOOR_Y or bird.y < 0:
            running = False

        draw_window(win, [bird], pipes, base, score, gen=0, pipe_index=pipe_index, best_fitness=score * 5.0)

    print(f"Replay finished with score: {score}")
    pygame.quit()


def run(
    config_path: str,
    generations: int = 50,
    target_score: int = 30,
    model_out: str = "best_bird.pkl",
) -> Optional[neat.DefaultGenome]:
    """Run NEAT neuroevolution and persist the winning genome."""
    global WINNER_GENOME, TARGET_SCORE
    WINNER_GENOME = None
    TARGET_SCORE = target_score

    config = neat.config.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_path,
    )

    population = neat.Population(config)
    population.add_reporter(neat.StdOutReporter(True))
    population.add_reporter(neat.StatisticsReporter())

    try:
        winner = population.run(eval_genomes, generations)
    except StopIteration:
        winner = WINNER_GENOME
        print("Training stopped early — target score reached!")

    if winner is not None:
        with open(model_out, "wb") as f:
            pickle.dump((winner, config), f)
        print(f"Best bird saved to {model_out}")

    return winner


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train or replay a NEAT Flappy Bird AI agent.")
    parser.add_argument(
        "--config",
        default=str(Path(__file__).resolve().parent / "utils" / "config-feedforward.txt"),
        help="Path to NEAT configuration file.",
    )
    parser.add_argument("--generations", type=int, default=50, help="Maximum generations to evolve.")
    parser.add_argument("--target-score", type=int, default=30, help="Early-stop pipe score threshold.")
    parser.add_argument("--model", default="best_bird.pkl", help="Checkpoint file path for winning genome.")
    parser.add_argument("--play-best", action="store_true", help="Replay the saved best genome.")
    parser.add_argument("--no-sensors", action="store_true", help="Hide neural network sensor lines.")
    parser.add_argument("--headless", action="store_true", help="Run with SDL dummy video driver.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
    DRAW_SENSORS = not args.no_sensors

    if args.play_best:
        play_best(Path(args.model))
    else:
        run(
            config_path=args.config,
            generations=args.generations,
            target_score=args.target_score,
            model_out=args.model,
        )
