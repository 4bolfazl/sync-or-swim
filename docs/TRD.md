# Project Document: "Sync or Swim" Anniversary Edition
**Version:** 1.0  
**Platform:** Python

---

## 1. Project Overview
"Sync or Swim" is a 2D pixel-art puzzle game inspired by the retro classic *Binary Land*. The player controls two characters simultaneously in a mirrored-movement environment. The game is designed to be a narrative gift, where each level represents a milestone in a relationship.

## 2. General Mechanics
### A. The "Binary" Movement System
* **Input:** Universal arrow keys/WASD control both characters.
* **Vertical:** Both characters move in the same direction (Up = both move Up).
* **Horizontal:** Mirrored movement. Pressing **Right** moves the Male character Right and the Female character Left.
* **Collision:** Characters cannot pass through "Wall" tiles.

### B. Combat & Traps
* **Projectile:** Both characters can fire a projectile. 
* **Range:** Projectiles travel a short distance (approx. 1-2 tiles) and destroy enemies or traps.
* **Trap State:** If a character hits a "Trap" asset, they are frozen in place. They remain stuck until the **other** character shoots the trap to free them.
* **Enemy State:** Colliding with an enemy is like hitting a trap. You get stuck until another player frees you. If the other player also gets stuck, a live gets decreased and level is reset. When all lives are lost, then you go to menu for a new game.

### C. The Win Condition
* A "Goal" object (Heart in a Cage) is located at the top of the level.
* **Both** characters must collide with the Goal object simultaneously to trigger the "Level Clear" state.

---

## 3. Data-Driven Asset Architecture
The engine must be completely decoupled from the level content. All visuals and logic triggers must be loaded from external files.

### A. Folder Structure
The programmer must implement a dynamic loader that looks for assets in level-specific folders:
```text
/assets
    /level_n (e.g., level_1)
        /tiles
            floor.png
            wall.png
            bg_overlay.png (Low opacity overlay)
        /entities
            player_a.png (Female)
            player_b.png (Male - with 'sitting' and 'standing' states)
            enemy.png (Brain)
            trap.png (Thinking/Logic bubble)
            projectile.png (Heart)
        /audio
            music.mp3
            sfx_shoot.wav
            sfx_win.wav