# ============================================================
#  engine/game.py
#  Classe principal: inicializa pygame, loop, superfícies, serviços.
# ============================================================

from __future__ import annotations

import pygame

from engine import settings
from engine.asset_manager import AssetManager
from engine.input_handler import InputHandler
from engine.scene_manager import SceneManager


class Game:
    """
    Núcleo da engine. Gerencia o loop principal e os serviços compartilhados.

    Superfícies:
        native_surface — resolução nativa (480×270). Todo desenho de jogo vai aqui.
        window         — superfície da janela OS (padrão 960×540, redimensionável).
                         Em fullscreen usa a resolução do monitor com letterbox.

    Serviços (acessíveis por qualquer cena via self.game.<serviço>):
        asset_manager  — carrega e cacheia sprites, sons e fontes
        input          — estado de teclado/mouse por frame
        scenes         — gerenciador de pilha de cenas

    Uso:
        game = Game()
        game.scenes.push(MinhaScene(game))
        game.run()
    """

    def __init__(self) -> None:
        pygame.init()
        pygame.mixer.init(
            frequency=settings.AUDIO_FREQUENCY,
            size=settings.AUDIO_SIZE,
            channels=settings.AUDIO_CHANNELS,
            buffer=settings.AUDIO_BUFFER,
        )

        # Janela e superfícies
        self._fullscreen: bool = False
        window_size = (settings.SCREEN_W * settings.SCALE, settings.SCREEN_H * settings.SCALE)
        self.window: pygame.Surface = pygame.display.set_mode(
            window_size, pygame.RESIZABLE
        )
        pygame.display.set_caption(settings.WINDOW_TITLE)

        # Superfície nativa: toda a lógica de jogo desenha aqui
        self.native_surface: pygame.Surface = pygame.Surface(
            (settings.SCREEN_W, settings.SCREEN_H)
        )

        # Viewport atual (atualizado em _compute_viewport)
        self._vp_scale: float = float(settings.SCALE)
        self._vp_offset_x: int = 0
        self._vp_offset_y: int = 0

        # Clock e tempo
        self.clock: pygame.time.Clock = pygame.time.Clock()
        self.dt: float = 0.0

        # Serviços
        self.asset_manager = AssetManager()
        self.input = InputHandler()
        self.scenes = SceneManager(self)

        self.running: bool = False

        self._compute_viewport()

    # ----------------------------------------------------------
    #  Loop principal
    # ----------------------------------------------------------

    def run(self) -> None:
        """Inicia o loop de jogo. Bloqueia até o usuário fechar a janela."""
        self.running = True
        while self.running:
            # Delta time em segundos (clamped para evitar espirais em debugger)
            raw_dt = self.clock.tick(settings.FPS)
            self.dt = min(raw_dt / 1000.0, 0.1)

            self._handle_events()
            self._update()
            self._draw()

            if self.scenes.is_empty():
                self.running = False

        self._shutdown()

    def _handle_events(self) -> None:
        self.input.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self._toggle_fullscreen()
            if event.type == pygame.VIDEORESIZE:
                self._compute_viewport()
            self.scenes.handle_event(event)

    def _update(self) -> None:
        self.scenes.update(self.dt)

    def _draw(self) -> None:
        self.native_surface.fill((0, 0, 0))
        self.scenes.draw(self.native_surface)

        # Barras pretas (letterbox) quando a proporção da janela não bate
        self.window.fill((0, 0, 0))

        scaled_w = int(settings.SCREEN_W * self._vp_scale)
        scaled_h = int(settings.SCREEN_H * self._vp_scale)

        # scale_by usa escala inteira → sem blur (ideal para pixel art)
        scaled = pygame.transform.scale_by(self.native_surface, self._vp_scale)
        self.window.blit(scaled, (self._vp_offset_x, self._vp_offset_y))
        pygame.display.flip()

    # ----------------------------------------------------------
    #  Utilitários
    # ----------------------------------------------------------

    def _compute_viewport(self) -> None:
        """
        Recalcula a escala inteira e o offset de letterbox com base
        no tamanho atual da janela. Deve ser chamado após qualquer
        resize ou toggle de fullscreen.

        Estratégia:
        - Usa a maior escala inteira que caiba na janela (sem blur).
        - Centraliza horizontalmente e verticalmente (barras pretas).
        """
        win_w, win_h = self.window.get_size()
        # Maior escala inteira que cabe em ambas as dimensões
        scale = max(1, min(win_w // settings.SCREEN_W, win_h // settings.SCREEN_H))

        scaled_w = settings.SCREEN_W * scale
        scaled_h = settings.SCREEN_H * scale

        self._vp_scale = float(scale)
        self._vp_offset_x = (win_w - scaled_w) // 2
        self._vp_offset_y = (win_h - scaled_h) // 2

        # Informa o InputHandler para que o mouse seja convertido corretamente
        self.input.set_viewport(self._vp_scale, self._vp_offset_x, self._vp_offset_y)

    def _toggle_fullscreen(self) -> None:
        """
        Alterna entre janela redimensionável e tela cheia (F11).

        Em tela cheia usa a resolução nativa do monitor. A engine
        aplica a maior escala inteira possível com letterbox preto,
        sem nenhum blur — pixel art sempre nítido.
        """
        self._fullscreen = not self._fullscreen
        if self._fullscreen:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(
                (settings.SCREEN_W * settings.SCALE, settings.SCREEN_H * settings.SCALE),
                pygame.RESIZABLE,
            )
        self._compute_viewport()

    def quit(self) -> None:
        """Encerra o loop de jogo de forma segura."""
        self.running = False

    def _shutdown(self) -> None:
        pygame.mixer.quit()
        pygame.quit()
