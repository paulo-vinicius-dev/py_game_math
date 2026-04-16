# ============================================================
#  engine/input_handler.py
#  Abstrai o estado do teclado e mouse por frame.
#  Chame update() uma vez por frame ANTES de scene.update().
# ============================================================

from __future__ import annotations

import pygame


class InputHandler:
    """
    Snapshot do estado de entrada a cada frame.

    Uso:
        input_handler.update()
        if input_handler.just_pressed(pygame.K_SPACE):
            ...
        axis = input_handler.get_axis()  # Vector2 normalizado
    """

    def __init__(self) -> None:
        self._held: set[int] = set()
        self._prev: set[int] = set()
        self.mouse_pos: pygame.Vector2 = pygame.Vector2(0, 0)
        self._mouse_held: tuple[bool, ...] = (False, False, False)
        self._mouse_prev: tuple[bool, ...] = (False, False, False)
        # Viewport de renderização — atualizado pelo Game a cada frame
        # para converter corretamente as coords do mouse (letterbox + escala)
        self._vp_scale: float = 1.0
        self._vp_offset_x: int = 0
        self._vp_offset_y: int = 0

    def set_viewport(self, scale: float, offset_x: int, offset_y: int) -> None:
        """
        Informa o InputHandler sobre o viewport atual.
        Deve ser chamado pelo Game sempre que a escala ou o offset mudar
        (resize, toggle fullscreen, etc.).

        Args:
            scale:    Fator de escala real (window_pixels / native_pixels).
            offset_x: Pixels de letterbox à esquerda.
            offset_y: Pixels de letterbox no topo.
        """
        self._vp_scale = scale
        self._vp_offset_x = offset_x
        self._vp_offset_y = offset_y

    def update(self) -> None:
        """Atualiza o estado de teclado e mouse. Chame uma vez por frame."""
        self._prev = self._held.copy()
        self._mouse_prev = self._mouse_held

        keys = pygame.key.get_pressed()
        self._held = {k for k in range(len(keys)) if keys[k]}

        raw_pos = pygame.mouse.get_pos()
        # Desconta letterbox e divide pela escala → coordenada nativa
        nx = (raw_pos[0] - self._vp_offset_x) / self._vp_scale
        ny = (raw_pos[1] - self._vp_offset_y) / self._vp_scale
        self.mouse_pos = pygame.Vector2(nx, ny)

        buttons = pygame.mouse.get_pressed()
        self._mouse_held = (bool(buttons[0]), bool(buttons[1]), bool(buttons[2]))

    # ----------------------------------------------------------
    #  Teclado
    # ----------------------------------------------------------

    def is_held(self, key: int) -> bool:
        """True enquanto a tecla estiver pressionada."""
        return key in self._held

    def just_pressed(self, key: int) -> bool:
        """True somente no frame em que a tecla foi pressionada."""
        return key in self._held and key not in self._prev

    def just_released(self, key: int) -> bool:
        """True somente no frame em que a tecla foi solta."""
        return key not in self._held and key in self._prev

    # ----------------------------------------------------------
    #  Mouse
    # ----------------------------------------------------------

    def mouse_held(self, button: int = 0) -> bool:
        """True enquanto o botão do mouse estiver pressionado (0=esq, 1=meio, 2=dir)."""
        return self._mouse_held[button]

    def mouse_just_pressed(self, button: int = 0) -> bool:
        return self._mouse_held[button] and not self._mouse_prev[button]

    def mouse_just_released(self, button: int = 0) -> bool:
        return not self._mouse_held[button] and self._mouse_prev[button]

    # ----------------------------------------------------------
    #  Eixos
    # ----------------------------------------------------------

    def get_axis(self) -> pygame.Vector2:
        """
        Retorna um Vector2 com os eixos horizontal e vertical baseados
        em WASD e setas direcionais.
        O vetor NÃO é normalizado aqui — normalize no código do player se quiser
        velocidade diagonal consistente.

        Retorno:
            x: -1 (esquerda) a +1 (direita)
            y: -1 (cima)     a +1 (baixo)
        """
        x = 0.0
        y = 0.0
        if self.is_held(pygame.K_a) or self.is_held(pygame.K_LEFT):
            x -= 1.0
        if self.is_held(pygame.K_d) or self.is_held(pygame.K_RIGHT):
            x += 1.0
        if self.is_held(pygame.K_w) or self.is_held(pygame.K_UP):
            y -= 1.0
        if self.is_held(pygame.K_s) or self.is_held(pygame.K_DOWN):
            y += 1.0
        return pygame.Vector2(x, y)

    def any_key_held(self) -> bool:
        return len(self._held) > 0
