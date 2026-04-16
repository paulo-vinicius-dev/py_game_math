# ============================================================
#  engine/entity.py
#  Classe base para todos os objetos do jogo.
#  Suporta Y-sort via depth_y property.
# ============================================================

from __future__ import annotations

import pygame


class Entity:
    """
    Objeto base do jogo com posição, sprite e suporte a Y-sort.

    Subclasses devem sobrescrever `update(dt)` para comportamento próprio.

    Y-sort (pseudo-3D Stardew Valley):
        Entidades são desenhadas em ordem crescente de `depth_y`.
        depth_y = position.y + rect.height + z_offset
        Isso representa o "pé" do sprite — quem está mais abaixo na tela
        é desenhado por cima.

    Args:
        position:  Posição inicial (canto superior esquerdo) em espaço-mundo.
        image:     Surface do sprite (pode ser placeholder colorido).
        z_offset:  Ajuste fino do depth_y (útil para sprites altos/largos).
        layer:     Nome do layer de renderização ("entities", "ui", etc.).
    """

    def __init__(
        self,
        position: pygame.Vector2,
        image: pygame.Surface,
        z_offset: int = 0,
        layer: str = "entities",
    ) -> None:
        self.position: pygame.Vector2 = pygame.Vector2(position)
        self.velocity: pygame.Vector2 = pygame.Vector2(0, 0)
        self.image: pygame.Surface = image
        self.rect: pygame.Rect = image.get_rect(topleft=(int(position.x), int(position.y)))
        self.z_offset: int = z_offset
        self.layer: str = layer
        self.visible: bool = True
        self.tags: set[str] = set()

    # ----------------------------------------------------------
    #  Propriedades
    # ----------------------------------------------------------

    @property
    def depth_y(self) -> float:
        """
        Valor usado para Y-sort.
        Representa o "pé" da entidade no mundo.
        Entidades com depth_y maior são desenhadas na frente.
        """
        return self.position.y + self.rect.height + self.z_offset

    @property
    def world_center(self) -> pygame.Vector2:
        return pygame.Vector2(self.rect.centerx, self.rect.centery)

    # ----------------------------------------------------------
    #  Update / Draw
    # ----------------------------------------------------------

    def update(self, dt: float) -> None:
        """
        Atualiza a entidade. Sobrescreva nas subclasses.
        Sincroniza self.rect com self.position.
        """
        self.rect.topleft = (int(self.position.x), int(self.position.y))

    def draw(self, surface: pygame.Surface, camera_offset: pygame.Vector2) -> None:
        """
        Desenha a entidade deslocada pelo offset da câmera.

        Args:
            surface:       Surface alvo (normalmente native_surface do Game).
            camera_offset: camera.position (canto superior esquerdo visível).
        """
        if not self.visible:
            return
        screen_x = int(self.position.x - camera_offset.x)
        screen_y = int(self.position.y - camera_offset.y)
        surface.blit(self.image, (screen_x, screen_y))

    # ----------------------------------------------------------
    #  Colisão
    # ----------------------------------------------------------

    def get_world_rect(self) -> pygame.Rect:
        """Rect em espaço-mundo (alias para self.rect)."""
        return self.rect

    def collides_with(self, other: Entity) -> bool:
        return self.rect.colliderect(other.rect)

    # ----------------------------------------------------------
    #  Tags (sistema simples de categorização)
    # ----------------------------------------------------------

    def add_tag(self, tag: str) -> None:
        self.tags.add(tag)

    def has_tag(self, tag: str) -> bool:
        return tag in self.tags

    def remove_tag(self, tag: str) -> None:
        self.tags.discard(tag)

    # ----------------------------------------------------------
    #  Debug
    # ----------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"pos={self.position}, layer={self.layer!r}, tags={self.tags})"
        )
