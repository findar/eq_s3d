// controls.ts — first-person WASD + pointer-lock mouse look.
//
// IMPORTANT: EverQuest zones are Z-up (Z is the vertical axis), while Three.js
// defaults to Y-up. We orient the camera for a Z-up world: yaw rotates around
// Z, pitch tilts up/down, and "forward" is in the XY plane. This keeps the
// horizon level and movement intuitive instead of tilted.

import * as THREE from "three";

/** True when focus is in a form field: a text, number or range input, a
 *  checkbox, a select, a textarea or an editable node. Every Controls value
 *  is one of these, so the movement keys never act while a control has focus
 *  (S-63-Req-2): the camera skips them, and so do the page's other key
 *  handlers (main.ts, roomview.ts), which share this one rule. */
export function typingTarget(target: EventTarget | null): boolean {
  const el = target as HTMLElement | null;
  if (!el) return false;
  const tag = el.tagName;
  return tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA" || el.isContentEditable === true;
}

/** True when the focused element keeps the movement keys from the camera: a
 *  form field (typingTarget) or a button, such as the header's Generate, Map
 *  and Reset View (S-70-Req-1), where Space presses the button. Only the
 *  camera asks this; the page's other shortcuts (M for the map) still work on
 *  a focused button, so they keep to typingTarget. */
export function holdsMovementKeys(target: EventTarget | null): boolean {
  return typingTarget(target) || (target as HTMLElement | null)?.tagName === "BUTTON";
}

export class FirstPersonControls {
  private camera: THREE.PerspectiveCamera;
  private domElement: HTMLElement;
  private keys: Record<string, boolean> = {};
  private yaw = 0;      // rotation around world Z (looking left/right)
  private pitch = 0;    // tilt up/down
  private locked = false;

  private startPos = new THREE.Vector3(0, 0, 50);
  private startYaw = 0;
  private startPitch = 0;

  // Movement speeds in EQ units/sec (character ≈ 6 units tall)
  walkSpeed = 120;
  sprintSpeed = 400;

  onLockChange?: (locked: boolean) => void;

  constructor(camera: THREE.PerspectiveCamera, domElement: HTMLElement) {
    this.camera = camera;
    this.domElement = domElement;

    // Make the camera treat Z as up so the horizon stays level in our Z-up world.
    this.camera.up.set(0, 0, 1);

    // Ignore movement keys while a form field or a button has focus, so
    // WASD/Space/R edit the text (or press the button) instead of flying the
    // camera. We still record keyups so a key held before focusing one
    // doesn't get stuck down.
    document.addEventListener("keydown", (e) => {
      if (holdsMovementKeys(e.target)) return;
      this.keys[e.code] = true;
    });
    document.addEventListener("keyup", (e) => { this.keys[e.code] = false; });

    // Releasing pointer lock or blurring the window should clear held keys so
    // the camera doesn't keep drifting.
    const clearKeys = () => { this.keys = {}; };
    window.addEventListener("blur", clearKeys);

    domElement.addEventListener("click", () => {
      if (!this.locked) domElement.requestPointerLock();
    });

    document.addEventListener("pointerlockchange", () => {
      this.locked = document.pointerLockElement === domElement;
      this.onLockChange?.(this.locked);
    });

    document.addEventListener("mousemove", (e) => {
      if (!this.locked) return;
      this.yaw -= e.movementX * 0.0022;
      this.pitch -= e.movementY * 0.0022;
      const lim = Math.PI / 2 - 0.02;
      this.pitch = Math.max(-lim, Math.min(lim, this.pitch));
    });
  }

  /** Set the camera start position and the yaw it should face, and move the
   *  camera there unless `move` is false (another version of the same zone
   *  keeps the camera where it is; Reset View goes to the new start). */
  setStart(pos: THREE.Vector3, lookYaw = 0, move = true, lookPitch = 0): void {
    this.startPos.copy(pos);
    this.startYaw = lookYaw;
    this.startPitch = lookPitch;   // a look focus tilts down to what it frames (S-342)
    if (move) this.reset();
  }

  /** Snap the camera back to the starting position and orientation. */
  reset(): void {
    this.camera.position.copy(this.startPos);
    this.yaw = this.startYaw;
    this.pitch = this.startPitch;
    this._applyOrientation();
  }

  /** Compute the forward and right vectors for the current yaw/pitch (Z-up). */
  private _forward(): THREE.Vector3 {
    const cp = Math.cos(this.pitch);
    return new THREE.Vector3(
      Math.cos(this.yaw) * cp,
      Math.sin(this.yaw) * cp,
      Math.sin(this.pitch)
    );
  }

  private _right(): THREE.Vector3 {
    // Right is forward rotated -90° in the XY plane (independent of pitch).
    return new THREE.Vector3(Math.sin(this.yaw), -Math.cos(this.yaw), 0);
  }

  private _applyOrientation(): void {
    const target = this.camera.position.clone().add(this._forward());
    this.camera.lookAt(target);
  }

  update(dt: number): void {
    this._applyOrientation();

    // Sprint is the default pace in the viewer — the zones are large and
    // walk speed makes getting around tedious. Hold Shift to drop to the
    // slower walk speed for careful/close inspection.
    const speed =
      this.keys["ShiftLeft"] || this.keys["ShiftRight"]
        ? this.walkSpeed
        : this.sprintSpeed;

    const forward = this._forward();
    const right = this._right();
    const move = new THREE.Vector3();

    if (this.keys["KeyW"] || this.keys["ArrowUp"]) move.add(forward);
    if (this.keys["KeyS"] || this.keys["ArrowDown"]) move.sub(forward);
    if (this.keys["KeyD"] || this.keys["ArrowRight"]) move.add(right);
    if (this.keys["KeyA"] || this.keys["ArrowLeft"]) move.sub(right);
    // Vertical fly (world Z)
    if (this.keys["KeyE"] || this.keys["Space"]) move.z += 1;
    if (this.keys["KeyQ"]) move.z -= 1;

    if (move.lengthSq() > 0) {
      move.normalize().multiplyScalar(speed * dt);
      this.camera.position.add(move);
    }

    if (this.keys["KeyR"]) {
      this.reset();
    }
  }
}
