#!/usr/bin/env python3
"""
Command-line interface for the Embedding Sentence Matcher.
Provides easy-to-use tools for marketers to find and generate optimized content.
"""

import argparse
import sys
from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from embedding_matcher import EmbeddingMatcher
from sentence_generator import SentenceGenerator

console = Console()


def print_header():
    """Print application header."""
    console.print(Panel.fit(
        "[bold cyan]임베딩 문장 매칭 도구[/bold cyan]\n"
        "[dim]OpenAI Embeddings를 활용한 문장-문단 최적화 도구[/dim]",
        border_style="cyan"
    ))


def match_command(args):
    """Handle the match command."""
    console.print("\n[bold yellow]문장-문단 매칭 분석 시작...[/bold yellow]\n")

    matcher = EmbeddingMatcher()

    sentence = args.sentence

    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            paragraphs = [p.strip() for p in f.read().split('\n\n') if p.strip()]
    else:
        paragraphs = args.paragraphs

    if not paragraphs:
        console.print("[bold red]오류:[/bold red] 비교할 문단을 제공해주세요.", style="red")
        return

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("임베딩 계산 및 유사도 분석 중...", total=None)
        results = matcher.match_sentence_to_paragraphs(
            sentence,
            paragraphs,
            top_k=args.top_k
        )
        progress.stop()

    table = Table(title=f"\n매칭 결과 (상위 {len(results)}개)", show_header=True, header_style="bold magenta")
    table.add_column("순위", style="cyan", width=6)
    table.add_column("점수", style="green", width=10)
    table.add_column("문단", style="white", width=60)

    for result in results:
        score_color = "green" if result['score'] >= 80 else "yellow" if result['score'] >= 60 else "red"
        table.add_row(
            str(result['rank']),
            f"[{score_color}]{result['score']:.2f}%[/{score_color}]",
            result['paragraph'][:100] + "..." if len(result['paragraph']) > 100 else result['paragraph']
        )

    console.print(table)

    console.print(f"\n[bold]최고 점수:[/bold] [green]{results[0]['score']:.2f}%[/green]")
    console.print(f"[bold]최저 점수:[/bold] [red]{results[-1]['score']:.2f}%[/red]")
    console.print(f"[bold]평균 점수:[/bold] {sum(r['score'] for r in results) / len(results):.2f}%\n")


def generate_command(args):
    """Handle the generate command."""
    console.print("\n[bold yellow]고득점 문장 생성 중...[/bold yellow]\n")

    generator = SentenceGenerator()

    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            target = f.read().strip()
    else:
        target = args.target

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("GPT로 문장 생성 중...", total=None)
        results = generator.generate_and_score(
            target,
            num_variations=args.num,
            style=args.style
        )
        progress.stop()

    table = Table(title=f"\n생성된 고득점 문장 (스타일: {args.style})", show_header=True, header_style="bold magenta")
    table.add_column("순위", style="cyan", width=6)
    table.add_column("점수", style="green", width=10)
    table.add_column("생성된 문장", style="white", width=70)

    for result in results:
        score_color = "green" if result['score'] >= 80 else "yellow" if result['score'] >= 60 else "red"
        table.add_row(
            str(result['rank']),
            f"[{score_color}]{result['score']:.2f}%[/{score_color}]",
            result['sentence']
        )

    console.print(table)

    console.print(f"\n[bold green]최고 점수 문장:[/bold green]")
    console.print(Panel(results[0]['sentence'], border_style="green"))
    console.print(f"[bold]점수:[/bold] [green]{results[0]['score']:.2f}%[/green]\n")


def optimize_command(args):
    """Handle the optimize command."""
    console.print("\n[bold yellow]문장 최적화 중...[/bold yellow]\n")

    generator = SentenceGenerator()

    if args.target_file:
        with open(args.target_file, 'r', encoding='utf-8') as f:
            target = f.read().strip()
    else:
        target = args.target

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("문장 최적화 진행 중...", total=None)
        result = generator.optimize_sentence(
            args.sentence,
            target,
            iterations=args.iterations
        )
        progress.stop()

    console.print("\n[bold]원본 문장:[/bold]")
    console.print(Panel(result['original'], border_style="red"))
    console.print(f"[bold]점수:[/bold] {result['original_score']:.2f}%\n")

    console.print("[bold green]최적화된 문장:[/bold green]")
    console.print(Panel(result['optimized'], border_style="green"))
    console.print(f"[bold]점수:[/bold] [green]{result['optimized_score']:.2f}%[/green]")

    improvement_color = "green" if result['improvement'] > 0 else "red"
    console.print(f"[bold]개선도:[/bold] [{improvement_color}]{result['improvement']:+.2f}%[/{improvement_color}]\n")


def headlines_command(args):
    """Handle the headlines command."""
    console.print("\n[bold yellow]마케팅 헤드라인 생성 중...[/bold yellow]\n")

    generator = SentenceGenerator()

    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            target = f.read().strip()
    else:
        target = args.target

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("헤드라인 생성 중...", total=None)
        results = generator.generate_headlines(target, num_headlines=args.num)
        progress.stop()

    table = Table(title="\n생성된 마케팅 헤드라인", show_header=True, header_style="bold magenta")
    table.add_column("순위", style="cyan", width=6)
    table.add_column("점수", style="green", width=10)
    table.add_column("헤드라인", style="white", width=70)

    for result in results:
        score_color = "green" if result['score'] >= 80 else "yellow" if result['score'] >= 60 else "red"
        table.add_row(
            str(result['rank']),
            f"[{score_color}]{result['score']:.2f}%[/{score_color}]",
            result['headline']
        )

    console.print(table)
    console.print(f"\n[bold green]추천 헤드라인:[/bold green]")
    console.print(Panel(results[0]['headline'], border_style="green"))
    console.print(f"[bold]점수:[/bold] [green]{results[0]['score']:.2f}%[/green]\n")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="임베딩 문장 매칭 도구 - OpenAI를 활용한 문장-문단 최적화",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest='command', help='사용 가능한 명령어')

    match_parser = subparsers.add_parser('match', help='문장과 문단들 간의 유사도 매칭')
    match_parser.add_argument('sentence', help='매칭할 대상 문장')
    match_parser.add_argument('paragraphs', nargs='*', help='비교할 문단들')
    match_parser.add_argument('-f', '--file', help='문단이 포함된 파일 경로')
    match_parser.add_argument('-k', '--top-k', type=int, help='상위 K개 결과만 표시')

    generate_parser = subparsers.add_parser('generate', help='고득점 문장 생성')
    generate_parser.add_argument('target', help='목표 문단')
    generate_parser.add_argument('-f', '--file', help='목표 문단이 포함된 파일')
    generate_parser.add_argument('-n', '--num', type=int, default=5, help='생성할 문장 개수 (기본: 5)')
    generate_parser.add_argument('-s', '--style', choices=['marketing', 'professional', 'casual', 'technical'],
                                  default='marketing', help='문장 스타일')

    optimize_parser = subparsers.add_parser('optimize', help='문장 최적화')
    optimize_parser.add_argument('sentence', help='최적화할 문장')
    optimize_parser.add_argument('target', help='목표 문단')
    optimize_parser.add_argument('-f', '--target-file', help='목표 문단 파일')
    optimize_parser.add_argument('-i', '--iterations', type=int, default=3, help='최적화 반복 횟수')

    headlines_parser = subparsers.add_parser('headlines', help='마케팅 헤드라인 생성')
    headlines_parser.add_argument('target', help='목표 컨텐츠')
    headlines_parser.add_argument('-f', '--file', help='목표 컨텐츠 파일')
    headlines_parser.add_argument('-n', '--num', type=int, default=5, help='생성할 헤드라인 개수')

    args = parser.parse_args()

    if not args.command:
        print_header()
        parser.print_help()
        return

    print_header()

    try:
        if args.command == 'match':
            match_command(args)
        elif args.command == 'generate':
            generate_command(args)
        elif args.command == 'optimize':
            optimize_command(args)
        elif args.command == 'headlines':
            headlines_parser(args)
    except Exception as e:
        console.print(f"\n[bold red]오류 발생:[/bold red] {str(e)}\n", style="red")
        sys.exit(1)


if __name__ == "__main__":
    main()
