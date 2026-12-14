//
//  InlineAreaAnnotateWindow.swift
//  Snapzy
//
//  Per-display overlays for selecting and annotating a screenshot region.
//

import AppKit
import SwiftUI

@MainActor
final class InlineAreaAnnotateCoordinator {
  static let shared = InlineAreaAnnotateCoordinator()
  private var activeWindows: [InlineAreaAnnotatePanel] = []
  private var previouslyActiveApplication: NSRunningApplication?

  func start(
    screens: [NSScreen],
    primaryDisplayID: CGDirectDisplayID,
    backdrops: [CGDirectDisplayID: AreaSelectionBackdrop],
    frozenSession: FrozenAreaCaptureSession,
    saveDirectory: URL,
    outputFormat: ImageFormat,
    context: CaptureContext = .empty,
    prefetchedContentTask: ShareableContentPrefetchTask? = nil,
    excludeOwnApplication: Bool = false,
    onHandOff: (@MainActor (InlineAreaCaptureMode, CGRect) -> Void)? = nil,
    onComplete: @escaping (CaptureResult) -> Void
  ) {
    closeActiveWindows()
    let availableScreens = screens.filter { screen in
      guard let displayID = screen.displayID else { return false }
      return backdrops[displayID] != nil
    }
    guard !availableScreens.isEmpty else {
      onComplete(.failure(.noDisplayFound))
      return
    }

    previouslyActiveApplication = NSWorkspace.shared.frontmostApplication
    NSApp.activate(ignoringOtherApps: true)

    let wrappedOnComplete: (CaptureResult) -> Void = { [weak self] result in
      guard let self else {
        onComplete(result)
        return
      }
      self.previouslyActiveApplication?.activate(options: [])
      self.previouslyActiveApplication = nil
      onComplete(result)
    }

    let desktopFrame = InlineAreaAnnotateSession.desktopFrame(for: availableScreens.map(\.frame))
    let displays = availableScreens.compactMap { screen -> InlineAreaAnnotateDisplay? in
      guard let displayID = screen.displayID,
            let backdrop = backdrops[displayID] else { return nil }
      return InlineAreaAnnotateDisplay(
        displayID: displayID,
        screenFrame: screen.frame,
        localFrame: InlineAreaAnnotateSession.localFrame(for: screen.frame, in: desktopFrame),
        controlInsets: InlineAreaControlInsets(screen: screen),
        backdropImage: NSImage(cgImage: backdrop.image, size: screen.frame.size),
        backdropCGImage: backdrop.image
      )
    }
    guard !displays.isEmpty else {
      wrappedOnComplete(.failure(.noDisplayFound))
      return
    }

    let session = InlineAreaAnnotateSession(
      primaryDisplayID: primaryDisplayID,
      desktopFrame: desktopFrame,
      displays: displays,
      frozenSession: frozenSession,
      saveDirectory: saveDirectory,
      outputFormat: outputFormat,
      context: context,
      prefetchedContentTask: prefetchedContentTask,
      excludeOwnApplication: excludeOwnApplication,
      onComplete: wrappedOnComplete
    )
    session.onHandOff = onHandOff

    let windows = displays.map { display in
      InlineAreaAnnotatePanel(display: display, session: session)
    }
    activeWindows = windows

    for window in windows {
      window.onClose = { [weak self, weak window] in
        guard let self, let window else { return }
        self.activeWindows.removeAll { $0 === window }
      }
      session.attach(window: window)
      window.orderFrontRegardless()
      if window.displayID == primaryDisplayID {
        window.makeKey()
      }
    }
    if !windows.contains(where: { $0.displayID == primaryDisplayID }) {
      windows.first?.makeKey()
    }
  }

  private func closeActiveWindows() {
    let windows = activeWindows
    activeWindows.removeAll()
    for window in windows {
      window.close()
    }
    previouslyActiveApplication?.activate(options: [])
    previouslyActiveApplication = nil
  }
}

final class InlineAreaAnnotatePanel: NSPanel {
  var onClose: (() -> Void)?
  let displayID: CGDirectDisplayID

  private let session: InlineAreaAnnotateSession
  private var didNotifyClose = false

  init(display: InlineAreaAnnotateDisplay, session: InlineAreaAnnotateSession) {
    displayID = display.displayID
    self.session = session
    super.init(
      contentRect: display.screenFrame,
      styleMask: [.borderless, .nonactivatingPanel],
      backing: .buffered,
      defer: false
    )

    isFloatingPanel = true
    isOpaque = false
    backgroundColor = .clear
    level = .screenSaver
    ignoresMouseEvents = false
    acceptsMouseMovedEvents = true
    isReleasedWhenClosed = false
    hasShadow = false
    hidesOnDeactivate = false
    collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary]
    animationBehavior = .none
    becomesKeyOnlyIfNeeded = true

    isMovable = false
    isMovableByWindowBackground = false
    minSize = display.screenFrame.size
    maxSize = display.screenFrame.size
    if let nsAppearance = ThemeManager.shared.nsAppearance {
      appearance = nsAppearance
    } else {
      let isDark = ThemeManager.shared.systemAppearance == .dark
      appearance = NSAppearance(named: isDark ? .darkAqua : .aqua)
    }

    let rootView = InlineAreaAnnotateRootView(
      session: session,
      display: display
    )
    .preferredColorScheme(ThemeManager.shared.systemAppearance)
    let hostingView = InlineAreaHostingView(rootView: rootView)
    contentView = hostingView
  }

  override var canBecomeKey: Bool {
    true
  }

  override var canBecomeMain: Bool {
    false
  }

  override func setFrame(_ frameRect: NSRect, display displayFlag: Bool) {
    self.minSize = frameRect.size
    self.maxSize = frameRect.size
    super.setFrame(frameRect, display: displayFlag)
  }

  override func keyDown(with event: NSEvent) {
    if session.handleKeyEvent(event) { return }
    super.keyDown(with: event)
  }

  override func keyUp(with event: NSEvent) {
    if session.handleKeyEvent(event) { return }
    super.keyUp(with: event)
  }

  override func close() {
    super.close()
    guard !didNotifyClose else { return }
    didNotifyClose = true
    session.windowDidClose()
    onClose?()
  }
}

private final class InlineAreaHostingView: NSHostingView<AnyView> {
  convenience init<Content: View>(rootView: Content) {
    self.init(rootView: AnyView(rootView))
  }

  required init(rootView: AnyView) {
    super.init(rootView: rootView)
  }

  @available(*, unavailable)
  required init?(coder _: NSCoder) {
    fatalError("init(coder:) has not been implemented")
  }

  override func acceptsFirstMouse(for _: NSEvent?) -> Bool {
    true
  }
}

private struct InlineAreaAnnotateRootView: View {
  @ObservedObject var session: InlineAreaAnnotateSession
  let display: InlineAreaAnnotateDisplay

  @State private var movingStartRect: CGRect?
  @State private var movingPreviewRect: CGRect?
  @State private var resizingStartRect: CGRect?
  @State private var resizePreviewRect: CGRect?
  @State private var activeResizeHandle: InlineAreaResizeHandle?
  @State private var cursorIndicatorPoint: CGPoint?
  @State private var railSize = InlineAreaLayout.estimatedRailSize
  @State private var propertiesSize = InlineAreaLayout.estimatedPropertiesSize

  var body: some View {
    GeometryReader { geometry in
      // The finer-grained AX element highlight (a button, a popup, an element inside a browser
      // page) takes priority over the whole-window highlight when both are present.
      let hoveredHighlightScreenRect = session.hoveredSmartElementRect ?? session.hoveredWindowCandidate?.target.frame
      let hoveredWindowDesktopRect = hoveredHighlightScreenRect.map {
        InlineAreaAnnotateSession.localFrame(for: $0, in: session.desktopFrame)
      }
      // With no window under the pointer, hovering previews the whole display — what a plain
      // click would select — so the user always sees the range before clicking.
      let hoverDisplayRect: CGRect? = session.phase == .selecting && session.selectionRect == nil
        && hoveredWindowDesktopRect == nil && isPointerOnThisDisplay
        ? display.localFrame : nil
      let desktopRect = resizePreviewRect ?? movingPreviewRect ?? session.selectionRect
        ?? hoveredWindowDesktopRect ?? hoverDisplayRect
      let viewportRect = desktopRect.map(rectInViewport)
      let isSelectionPreviewing = resizePreviewRect != nil || movingPreviewRect != nil
      let showsCursorIndicator = movingPreviewRect != nil
      // Pointer position for the drawn crosshair / magnifier during `.selecting`. Prefer the
      // session-published desktop point, which the drag local monitor keeps fresh while it
      // consumes `.leftMouseDragged` (starving the SwiftUI gesture that feeds
      // `cursorIndicatorPoint`) — otherwise this chrome freezes at the drag-start point.
      // Gated to this display's bounds: each per-display panel only renders the pointer
      // chrome while the pointer is actually on that display.
      let viewportBounds = CGRect(origin: .zero, size: display.localFrame.size)
      let selectingPointerPoint = (session.selectionPointerLocation.map(viewportPoint(for:)) ?? cursorIndicatorPoint)
        .flatMap { viewportBounds.contains($0) ? $0 : nil }

      ZStack(alignment: .topLeading) {
        ForEach(session.displays) { backdropDisplay in
          Image(nsImage: backdropDisplay.backdropImage)
            .resizable()
            .frame(width: backdropDisplay.localFrame.width, height: backdropDisplay.localFrame.height)
            .position(
              x: backdropDisplay.localFrame.midX - display.localFrame.minX,
              y: backdropDisplay.localFrame.midY - display.localFrame.minY
            )
        }

        selectionDimLayer(size: geometry.size, rect: viewportRect)

        if session.phase == .annotating {
          // Clicking the dimmed area outside the selection finishes the capture. Sits below
          // the canvas, rail, panel and handles so their clicks keep working.
          finishOnOutsideClickLayer(size: geometry.size)
        }

        if let desktopRect, let viewportRect {
          if session.phase == .annotating {
            annotateSurface(rect: viewportRect, usesBackdropPreview: isSelectionPreviewing)
            if session.isMoveModifierActive {
              spaceMoveHitArea(rect: viewportRect, desktopRect: desktopRect)
            }
            resizeHandles(rect: viewportRect, desktopRect: desktopRect)
            if session.controlDisplayID(for: desktopRect) == display.displayID {
              controls(rect: viewportRect, desktopRect: desktopRect, containerSize: geometry.size)
            }
          } else {
            selectionBorder(rect: viewportRect)
            if session.selectionRect == nil {
              hoverTargetLabel(rect: viewportRect, desktopRect: desktopRect)
            }
          }
        }

        if showsCursorIndicator, let cursorIndicatorPoint {
          InlineAreaCursorIndicator(point: cursorIndicatorPoint)
        }

        if session.phase == .selecting {
          InlineAreaCaptureModeSwitch(session: session)
            .fixedSize()
            .position(
              x: display.localFrame.width / 2,
              y: display.controlInsets.controlTopPadding + InlineAreaCaptureModeSwitch.height / 2
            )

          InlineAreaMagnifierOverlay(
            backdropImage: display.backdropCGImage,
            point: selectingPointerPoint.map { appKitLocalPoint(fromViewportPoint: $0) },
            hostSize: display.localFrame.size,
            showsByDefault: session.showsMagnifierByDefault,
            showsColorPanel: session.showsMagnifierColorPanel,
            onHostViewReady: { hostView in
              session.registerMagnifierHostView(hostView, for: display.displayID)
            }
          )
          // `display.localFrame.size`, not `geometry.size` — the latter isn't reliably
          // settled on the first frame this view appears (see `appKitLocalPoint`), and this
          // display's true size is already known without needing SwiftUI to measure it.
          .frame(width: display.localFrame.width, height: display.localFrame.height)
          .allowsHitTesting(false)

          // The real system cursor is hidden for the whole `.selecting` phase
          // (`InlineAreaAnnotateSession.cursorHider`) — draw the same crosshair image
          // ourselves instead, mirroring plain area screenshot's `cursorProxyLayer`. Native
          // `NSCursor.set()` is not used here: on this `.nonactivatingPanel` configuration the
          // WindowServer can silently stop rendering it after roughly a second of no new mouse
          // events, even though the app's own cursor bookkeeping stays correct the whole time.
          if let selectingPointerPoint {
            InlineAreaSystemCrosshairProxy(point: selectingPointerPoint)
          }
        }
      }
      .coordinateSpace(name: InlineAreaCoordinateSpace.root)
      .onContinuousHover(coordinateSpace: .named(InlineAreaCoordinateSpace.root)) { phase in
        switch phase {
        case let .active(location):
          cursorIndicatorPoint = location
          if session.phase == .selecting {
            session.selectionPointerLocation = desktopPoint(for: location)
          }
          updateNativeCursorForIndicator(showsCursorIndicator)
          if session.phase == .selecting {
            session.updateHoveredWindow(atScreenPoint: screenPoint(fromDesktopPoint: desktopPoint(for: location)))
          }
        case .ended:
          cursorIndicatorPoint = nil
          if session.phase == .selecting {
            session.selectionPointerLocation = nil
          }
          InlineAreaNativeCursor.restoreArrow()
          session.hoveredWindowCandidate = nil
          session.hoveredSmartElementRect = nil
        }
      }
      .inlineAreaSelectionGesture(selectionGesture, isEnabled: session.phase == .selecting)
    }
    .ignoresSafeArea()
    .onAppear {
      guard session.phase == .selecting, cursorIndicatorPoint == nil else { return }
      // `onContinuousHover` only reports a position once AppKit delivers an actual hover
      // event, which isn't guaranteed to happen immediately for a window that just appeared
      // under an already-stationary pointer — without this, the magnifier/drawn crosshair can
      // stay invisible until the user moves the mouse. Seed it from the real system location
      // instead, same as a real hover would report.
      let candidate = viewportPoint(for: session.currentDesktopMouseLocation)
      let inBounds = (0 ... display.localFrame.width).contains(candidate.x)
        && (0 ... display.localFrame.height).contains(candidate.y)
      if inBounds {
        cursorIndicatorPoint = candidate
        session.selectionPointerLocation = desktopPoint(for: candidate)
        session.updateHoveredWindow(atScreenPoint: screenPoint(fromDesktopPoint: session.currentDesktopMouseLocation))
      }
    }
  }

  /// Only reports the press: `InlineAreaAnnotateSession.beginPress` takes it from mouseDown
  /// on via its own event monitor, which consumes the drag and release events.
  private var selectionGesture: some Gesture {
    DragGesture(minimumDistance: 0, coordinateSpace: .named(InlineAreaCoordinateSpace.root))
      .onChanged { value in
        guard session.phase == .selecting else { return }
        cursorIndicatorPoint = value.location
        session.beginPress(at: desktopPoint(for: value.startLocation))
      }
      .onEnded { _ in
        session.endPressIfActive()
        cursorIndicatorPoint = nil
        InlineAreaNativeCursor.restoreArrow()
      }
  }

  private func rectInViewport(_ desktopRect: CGRect) -> CGRect {
    desktopRect.offsetBy(dx: -display.localFrame.minX, dy: -display.localFrame.minY)
  }

  private func desktopPoint(for viewportPoint: CGPoint) -> CGPoint {
    CGPoint(
      x: viewportPoint.x + display.localFrame.minX,
      y: viewportPoint.y + display.localFrame.minY
    )
  }

  /// Inverse of `desktopPoint(for:)` — converts the session-published desktop point into
  /// this display's viewport space for the selection chrome in `body` (crosshair proxy,
  /// magnifier), and seeds the initial pointer position in `.onAppear`.
  private func viewportPoint(for desktopPoint: CGPoint) -> CGPoint {
    CGPoint(
      x: desktopPoint.x - display.localFrame.minX,
      y: desktopPoint.y - display.localFrame.minY
    )
  }

  /// Inverse of `InlineAreaAnnotateSession.localDesktopPoint(for:)` — converts this session's
  /// desktop coordinate space back to real AppKit global screen coordinates, the space
  /// `WindowCaptureTarget.frame` (and so `WindowSelectionSnapshot.hitTest(at:)`) uses.
  private func screenPoint(fromDesktopPoint point: CGPoint) -> CGPoint {
    CGPoint(x: point.x + session.desktopFrame.minX, y: session.desktopFrame.maxY - point.y)
  }

  /// `AreaSelectionMagnifier` expects AppKit-convention points (bottom-left origin, matching
  /// the `NSView` it was built for); SwiftUI's viewport coordinate space is top-left origin.
  /// Flips against `display.localFrame.height` — the display's actual, already-known size —
  /// rather than a `GeometryReader` measurement, which isn't reliably settled on the very
  /// first frame this view appears and previously produced a wrong (bottom-left-of-screen)
  /// position for the magnifier until the first real pointer move corrected it.
  private func appKitLocalPoint(fromViewportPoint point: CGPoint) -> CGPoint {
    CGPoint(x: point.x, y: display.localFrame.height - point.y)
  }

  private func selectionDimLayer(size: CGSize, rect: CGRect?) -> some View {
    Canvas { context, canvasSize in
      var path = Path(CGRect(origin: .zero, size: canvasSize))
      if let rect {
        path.addPath(Path(rect.standardized))
      }
      context.fill(path, with: .color(.black.opacity(0.42)), style: FillStyle(eoFill: true))
    }
    .frame(width: size.width, height: size.height)
  }

  private func annotateSurface(rect: CGRect, usesBackdropPreview: Bool) -> some View {
    let imageSize = session.state.sourceImage?.size ?? rect.size
    let displayScale = max(rect.width / max(imageSize.width, 1), 0.0001)

    return ZStack {
      if !usesBackdropPreview, let image = session.state.effectiveSourceImage {
        Image(nsImage: image)
          .resizable()
          .frame(width: rect.width, height: rect.height)
      }

      CanvasDrawingView(
        state: session.state,
        displayScale: displayScale,
        canvasBounds: CGRect(origin: .zero, size: imageSize),
        acceptsFirstMouse: true,
        onDoubleClick: { session.copyAndClose() }
      )
      .frame(width: rect.width, height: rect.height)

      if session.state.editingTextAnnotationId != nil {
        TextEditOverlay(
          state: session.state,
          scale: displayScale,
          canvasBounds: CGRect(origin: .zero, size: imageSize)
        )
        .frame(width: rect.width, height: rect.height)
        .clipped()
      }
    }
    .frame(width: rect.width, height: rect.height)
    .overlay(
      selectionBorder(rect: CGRect(origin: .zero, size: rect.size))
        .allowsHitTesting(false)
    )
    .position(x: rect.midX, y: rect.midY)
  }

  /// True while the pointer is over this display's panel (hover or the session's pointer).
  private var isPointerOnThisDisplay: Bool {
    let bounds = CGRect(origin: .zero, size: display.localFrame.size)
    if let point = session.selectionPointerLocation.map(viewportPoint(for:)) ?? cursorIndicatorPoint {
      return bounds.contains(point)
    }
    return false
  }

  /// "Google Chrome · 1440 × 900" for a hovered window, just the size for a whole display.
  private func hoverTargetLabel(rect: CGRect, desktopRect: CGRect) -> some View {
    let size = "\(Int(desktopRect.width.rounded())) × \(Int(desktopRect.height.rounded()))"
    let appName = session.hoveredWindowCandidate?.target.ownerPID
      .flatMap { NSRunningApplication(processIdentifier: $0)?.localizedName }
    let text = appName.map { "\($0) · \(size)" } ?? size
    let labelHeight: CGFloat = 24
    let y = rect.minY - labelHeight - 6 >= 0 ? rect.minY - labelHeight / 2 - 6 : rect.minY + labelHeight / 2 + 6
    return Text(text)
      .font(.system(size: 12, weight: .semibold))
      .foregroundColor(.white)
      .lineLimit(1)
      .padding(.horizontal, 8)
      .frame(height: labelHeight)
      .background(RoundedRectangle(cornerRadius: 6, style: .continuous).fill(Color.black.opacity(0.62)))
      .fixedSize()
      // Centered at the rect's left edge, then shifted so its leading edge sits 8pt inside.
      .position(x: rect.minX + 8, y: y)
      .offset(x: estimatedLabelHalfWidth(text))
      .allowsHitTesting(false)
  }

  private func estimatedLabelHalfWidth(_ text: String) -> CGFloat {
    let width = (text as NSString).size(withAttributes: [.font: NSFont.systemFont(ofSize: 12, weight: .semibold)]).width
    return (width + 16) / 2
  }

  private func finishOnOutsideClickLayer(size: CGSize) -> some View {
    Color.clear
      .contentShape(Rectangle())
      .frame(width: size.width, height: size.height)
      .onTapGesture {
        if session.state.editingTextAnnotationId != nil {
          session.state.commitTextEditing()
        }
        Task { await session.finish() }
      }
  }

  private func spaceMoveHitArea(rect: CGRect, desktopRect: CGRect) -> some View {
    Color.clear
      .contentShape(Rectangle())
      .frame(width: rect.width, height: rect.height)
      .position(x: rect.midX, y: rect.midY)
      .gesture(moveGesture(for: desktopRect))
      .onHover { hovering in
        if hovering {
          NSCursor.openHand.set()
        } else {
          NSCursor.arrow.set()
        }
      }
  }

  @ViewBuilder
  private func controls(rect: CGRect, desktopRect: CGRect, containerSize: CGSize) -> some View {
    let placement = InlineAreaControlGeometry.placement(
      for: rect,
      containerSize: containerSize,
      railSize: railSize,
      propertiesSize: propertiesSize,
      controlInsets: display.controlInsets
    )

    InlineAreaToolRail(session: session)
      .fixedSize()
      .background(InlineAreaSizeReader(size: $railSize))
      .position(placement.railCenter)
      .transaction { transaction in
        transaction.animation = nil
      }

    InlineAreaPropertiesPanel(state: session.state)
      .fixedSize()
      .background(InlineAreaSizeReader(size: $propertiesSize))
      .opacity(session.state.showsQuickPropertiesBar ? 1 : 0)
      .allowsHitTesting(session.state.showsQuickPropertiesBar)
      .position(placement.propertiesCenter)
      .transaction { transaction in
        transaction.animation = nil
      }
  }

  private func moveGesture(for desktopRect: CGRect) -> some Gesture {
    DragGesture(minimumDistance: 2, coordinateSpace: .named(InlineAreaCoordinateSpace.root))
      .onChanged { value in
        guard activeResizeHandle == nil else { return }
        if movingStartRect == nil {
          movingStartRect = desktopRect
        }
        guard let start = movingStartRect else { return }
        let previewRect = session.clampedSelectionPreview(
          for: start.offsetBy(dx: value.translation.width, dy: value.translation.height)
        )
        var transaction = Transaction()
        transaction.animation = nil
        withTransaction(transaction) {
          cursorIndicatorPoint = value.location
          movingPreviewRect = previewRect
        }
        updateNativeCursorForIndicator(true)
      }
      .onEnded { value in
        let start = movingStartRect ?? desktopRect
        let finalRect = session.clampedSelectionPreview(
          for: start.offsetBy(dx: value.translation.width, dy: value.translation.height)
        )
        var transaction = Transaction()
        transaction.animation = nil
        withTransaction(transaction) {
          session.moveSelection(to: finalRect, refreshImage: true)
          movingPreviewRect = nil
          movingStartRect = nil
        }
        cursorIndicatorPoint = nil
        InlineAreaNativeCursor.restoreOpenHand()
      }
  }

  @ViewBuilder
  private func resizeHandles(rect: CGRect, desktopRect: CGRect) -> some View {
    InlineAreaResizeHandlesOverlay()
      .frame(width: rect.width, height: rect.height)
      .position(x: rect.midX, y: rect.midY)
      .allowsHitTesting(false)

    ForEach(InlineAreaResizeHandle.allCases) { handle in
      InlineAreaResizeHandleHitTarget(handle: handle)
        .position(handle.position(in: rect))
        .gesture(resizeGesture(
          for: handle,
          desktopRect: desktopRect,
          containerSize: session.desktopFrame.size
        ))
    }
  }

  private func resizeGesture(
    for handle: InlineAreaResizeHandle,
    desktopRect: CGRect,
    containerSize: CGSize
  ) -> some Gesture {
    DragGesture(minimumDistance: 1, coordinateSpace: .global)
      .onChanged { value in
        if resizingStartRect == nil {
          resizingStartRect = desktopRect
        }
        guard let start = resizingStartRect else { return }
        let previewRect = resizedSelectionRect(
          from: start,
          handle: handle,
          translation: value.translation,
          containerSize: containerSize
        )
        var transaction = Transaction()
        transaction.animation = nil
        withTransaction(transaction) {
          activeResizeHandle = handle
          movingPreviewRect = nil
          resizePreviewRect = previewRect
        }
      }
      .onEnded { value in
        let start = resizingStartRect ?? desktopRect
        let finalRect = resizedSelectionRect(
          from: start,
          handle: handle,
          translation: value.translation,
          containerSize: containerSize
        )
        var transaction = Transaction()
        transaction.animation = nil
        withTransaction(transaction) {
          session.resizeSelection(to: finalRect, previousRect: start)
          resizePreviewRect = nil
          resizingStartRect = nil
          activeResizeHandle = nil
        }
      }
  }

  private func resizedSelectionRect(
    from start: CGRect,
    handle: InlineAreaResizeHandle,
    translation: CGSize,
    containerSize: CGSize
  ) -> CGRect {
    let rect = start.standardized
    let minSize = InlineAreaLayout.minimumSelectionSize
    var minX = rect.minX
    var maxX = rect.maxX
    var minY = rect.minY
    var maxY = rect.maxY

    if handle.adjustsLeft {
      minX = clamped(rect.minX + translation.width, min: 0, max: maxX - minSize)
    }
    if handle.adjustsRight {
      maxX = clamped(rect.maxX + translation.width, min: minX + minSize, max: containerSize.width)
    }
    if handle.adjustsTop {
      minY = clamped(rect.minY + translation.height, min: 0, max: maxY - minSize)
    }
    if handle.adjustsBottom {
      maxY = clamped(rect.maxY + translation.height, min: minY + minSize, max: containerSize.height)
    }

    return CGRect(x: minX, y: minY, width: maxX - minX, height: maxY - minY).standardized
  }

  private func selectionBorder(rect: CGRect) -> some View {
    Rectangle()
      .strokeBorder(
        session.captureMode == .recording ? InlineAreaChrome.recordingAccent : Color.white,
        lineWidth: InlineAreaResizeHandleChrome.borderWidth
      )
      .shadow(color: .black.opacity(0.45), radius: 2)
      .frame(width: rect.width, height: rect.height)
      .position(x: rect.midX, y: rect.midY)
  }

  private func clamped(_ value: CGFloat, min minValue: CGFloat, max maxValue: CGFloat) -> CGFloat {
    guard minValue <= maxValue else { return value }
    return min(max(value, minValue), maxValue)
  }

  /// Only relevant to `.annotating`-phase moving (`InlineAreaCursorIndicator`) — during
  /// `.selecting` the real cursor is already hidden for the whole phase
  /// (`InlineAreaAnnotateSession.cursorHider`) and `InlineAreaSystemCrosshairProxy` draws the
  /// crosshair instead, so there's nothing for this to do there.
  private func updateNativeCursorForIndicator(_ isIndicatorVisible: Bool) {
    guard session.phase != .selecting else { return }
    if isIndicatorVisible {
      InlineAreaNativeCursor.hide()
    } else {
      InlineAreaNativeCursor.restoreArrow()
    }
  }
}

private enum InlineAreaCoordinateSpace {
  static let root = "inline-area-annotate-root"
}

/// Bridges the shared `AreaSelectionMagnifier` (an AppKit/CALayer component) into this
/// SwiftUI-based selection view so screenshot-and-annotate shows the identical magnifier used
/// by plain area screenshot capture, instead of a second reimplementation. `point` is already
/// converted to AppKit-local coordinates by the caller; nil hides the magnifier without
/// tearing down the host view (which would drop the session's registration of it).
private struct InlineAreaMagnifierOverlay: NSViewRepresentable {
  let backdropImage: CGImage?
  let point: CGPoint?
  let hostSize: CGSize
  let showsByDefault: Bool
  let showsColorPanel: Bool
  let onHostViewReady: (InlineAreaMagnifierHostView) -> Void

  func makeNSView(context: Context) -> InlineAreaMagnifierHostView {
    let view = InlineAreaMagnifierHostView(frame: CGRect(origin: .zero, size: hostSize))
    view.displayBounds = CGRect(origin: .zero, size: hostSize)
    view.magnifier.showsColorPanel = showsColorPanel
    // Mirrors plain area screenshot capture: coordinates live in the magnifier panel while
    // it's active, and in `InlineAreaMagnifierHostView`'s own bubble (its equivalent of
    // `updateCoordinateIndicator`) while it's inactive — never both at once.
    view.magnifier.showsCoordinatesInPanel = true
    view.magnifier.resetZoom(showByDefault: showsByDefault)
    onHostViewReady(view)
    return view
  }

  func updateNSView(_ nsView: InlineAreaMagnifierHostView, context: Context) {
    // Set explicitly rather than read off `nsView.bounds`: AppKit only applies the frame from
    // this view's `.frame(width:height:)` SwiftUI modifier once its own layout pass runs, which
    // isn't guaranteed to have happened by the time `update(at:)` first fires — see
    // `InlineAreaMagnifierHostView.displayBounds`.
    nsView.displayBounds = CGRect(origin: .zero, size: hostSize)
    nsView.backdropImage = backdropImage
    if let point {
      nsView.update(at: point)
    } else {
      nsView.hide()
    }
  }
}

private struct InlineAreaCursorIndicator: View {
  let point: CGPoint

  private let frameSize: CGFloat = 28
  private let lineLength: CGFloat = 10

  var body: some View {
    Canvas { context, size in
      let center = CGPoint(x: size.width / 2, y: size.height / 2)
      var path = Path()
      path.move(to: CGPoint(x: center.x, y: center.y - lineLength))
      path.addLine(to: CGPoint(x: center.x, y: center.y + lineLength))
      path.move(to: CGPoint(x: center.x - lineLength, y: center.y))
      path.addLine(to: CGPoint(x: center.x + lineLength, y: center.y))

      context.stroke(path, with: .color(.black.opacity(0.5)), lineWidth: 4)
      context.stroke(path, with: .color(.white), lineWidth: 1.5)
    }
    .frame(width: frameSize, height: frameSize)
    .position(point)
    .allowsHitTesting(false)
  }
}

/// Drawn replacement for the real system cursor during `.selecting`, mirroring plain area
/// screenshot's `cursorProxyLayer`: draws the exact same crosshair image
/// (`NSCursor.vectorScreenshotCrosshairLight`) the real cursor would otherwise use, so the two
/// entry points look pixel-identical, while sidestepping the WindowServer's tendency to stop
/// rendering a native `NSCursor.set()` cursor on this `.nonactivatingPanel` configuration after
/// a period of no new mouse events (see `InlineAreaAnnotateSession.cursorHider`).
private struct InlineAreaSystemCrosshairProxy: View {
  let point: CGPoint

  var body: some View {
    Image(nsImage: NSCursor.vectorScreenshotCrosshairLight.image)
      .position(point)
      .allowsHitTesting(false)
  }
}

private enum InlineAreaNativeCursor {
  private static let hiddenCursor: NSCursor = {
    let image = NSImage(size: NSSize(width: 1, height: 1))
    let rep = NSBitmapImageRep(
      bitmapDataPlanes: nil,
      pixelsWide: 1,
      pixelsHigh: 1,
      bitsPerSample: 8,
      samplesPerPixel: 4,
      hasAlpha: true,
      isPlanar: false,
      colorSpaceName: .deviceRGB,
      bytesPerRow: 4,
      bitsPerPixel: 32
    )
    if let rep {
      if let bitmapData = rep.bitmapData {
        for offset in 0 ..< (rep.bytesPerRow * rep.pixelsHigh) {
          bitmapData[offset] = 0
        }
      }
      image.addRepresentation(rep)
    }
    return NSCursor(image: image, hotSpot: .zero)
  }()

  static func hide() {
    hiddenCursor.set()
  }

  static func restoreArrow() {
    NSCursor.arrow.set()
  }

  static func restoreOpenHand() {
    NSCursor.openHand.set()
  }
}

private struct InlineAreaSelectionGestureModifier<SelectionGesture: Gesture>: ViewModifier {
  let selectionGesture: SelectionGesture
  let isEnabled: Bool

  func body(content: Content) -> some View {
    if isEnabled {
      content
        .contentShape(Rectangle())
        .gesture(selectionGesture)
    } else {
      content
    }
  }
}

private extension View {
  func inlineAreaSelectionGesture<SelectionGesture: Gesture>(
    _ selectionGesture: SelectionGesture,
    isEnabled: Bool
  ) -> some View {
    modifier(InlineAreaSelectionGestureModifier(
      selectionGesture: selectionGesture,
      isEnabled: isEnabled
    ))
  }
}

struct InlineAreaControlInsets: Equatable {
  var top: CGFloat
  var leading: CGFloat
  var bottom: CGFloat
  var trailing: CGFloat

  static let zero = InlineAreaControlInsets()

  init(
    top: CGFloat = 0,
    leading: CGFloat = 0,
    bottom: CGFloat = 0,
    trailing: CGFloat = 0
  ) {
    self.top = max(0, top)
    self.leading = max(0, leading)
    self.bottom = max(0, bottom)
    self.trailing = max(0, trailing)
  }

  init(screen: NSScreen) {
    self.init(
      screenFrame: screen.frame,
      visibleFrame: screen.visibleFrame,
      safeAreaInsets: screen.safeAreaInsets
    )
  }

  init(
    screenFrame: CGRect,
    visibleFrame: CGRect,
    safeAreaInsets: NSEdgeInsets = NSEdgeInsets(top: 0, left: 0, bottom: 0, right: 0)
  ) {
    let visibleTop = max(0, screenFrame.maxY - visibleFrame.maxY)
    let visibleLeading = max(0, visibleFrame.minX - screenFrame.minX)
    let visibleBottom = max(0, visibleFrame.minY - screenFrame.minY)
    let visibleTrailing = max(0, screenFrame.maxX - visibleFrame.maxX)

    self.init(
      top: max(visibleTop, safeAreaInsets.top),
      leading: max(visibleLeading, safeAreaInsets.left),
      bottom: max(visibleBottom, safeAreaInsets.bottom),
      trailing: max(visibleTrailing, safeAreaInsets.right)
    )
  }

  var controlTopPadding: CGFloat {
    top + InlineAreaLayout.screenPadding
  }

  var controlLeadingPadding: CGFloat {
    leading + InlineAreaLayout.screenPadding
  }

  var controlBottomPadding: CGFloat {
    bottom + InlineAreaLayout.screenPadding
  }

  var controlTrailingPadding: CGFloat {
    trailing + InlineAreaLayout.screenPadding
  }
}

private enum InlineAreaResizeHandle: CaseIterable, Identifiable {
  case topLeft
  case top
  case topRight
  case right
  case bottomRight
  case bottom
  case bottomLeft
  case left

  var id: Self {
    self
  }

  var adjustsLeft: Bool {
    switch self {
    case .topLeft, .bottomLeft, .left:
      return true
    default:
      return false
    }
  }

  var adjustsRight: Bool {
    switch self {
    case .topRight, .right, .bottomRight:
      return true
    default:
      return false
    }
  }

  var adjustsTop: Bool {
    switch self {
    case .topLeft, .top, .topRight:
      return true
    default:
      return false
    }
  }

  var adjustsBottom: Bool {
    switch self {
    case .bottomLeft, .bottom, .bottomRight:
      return true
    default:
      return false
    }
  }

  var cursor: NSCursor {
    switch self {
    case .top, .bottom:
      return .resizeUpDown
    case .left, .right:
      return .resizeLeftRight
    case .topLeft, .bottomRight:
      return InlineAreaResizeCursor.diagonal(nwse: true)
    case .topRight, .bottomLeft:
      return InlineAreaResizeCursor.diagonal(nwse: false)
    }
  }

  func position(in rect: CGRect) -> CGPoint {
    switch self {
    case .topLeft:
      return CGPoint(x: rect.minX, y: rect.minY)
    case .top:
      return CGPoint(x: rect.midX, y: rect.minY)
    case .topRight:
      return CGPoint(x: rect.maxX, y: rect.minY)
    case .right:
      return CGPoint(x: rect.maxX, y: rect.midY)
    case .bottomRight:
      return CGPoint(x: rect.maxX, y: rect.maxY)
    case .bottom:
      return CGPoint(x: rect.midX, y: rect.maxY)
    case .bottomLeft:
      return CGPoint(x: rect.minX, y: rect.maxY)
    case .left:
      return CGPoint(x: rect.minX, y: rect.midY)
    }
  }
}

private enum InlineAreaResizeHandleChrome {
  static let borderWidth: CGFloat = 1.5
  static let hitSize: CGFloat = 24
  static let cornerLength: CGFloat = 20
  static let edgeLength: CGFloat = 24
  static let thickness: CGFloat = 3
}

private struct InlineAreaResizeHandlesOverlay: View {
  var body: some View {
    Canvas { context, size in
      let rect = CGRect(origin: .zero, size: size)
      let shortestSide = min(rect.width, rect.height)
      let cornerLength = min(
        InlineAreaResizeHandleChrome.cornerLength,
        max(10, shortestSide * 0.38)
      )

      drawCornerHandles(in: rect, length: cornerLength, context: &context)
      drawEdgeHandles(in: rect, cornerLength: cornerLength, context: &context)
    }
  }

  private func drawCornerHandles(
    in rect: CGRect,
    length: CGFloat,
    context: inout GraphicsContext
  ) {
    drawCorner(
      at: CGPoint(x: rect.minX, y: rect.minY),
      corner: .topLeft,
      length: length,
      context: &context
    )
    drawCorner(
      at: CGPoint(x: rect.maxX, y: rect.minY),
      corner: .topRight,
      length: length,
      context: &context
    )
    drawCorner(
      at: CGPoint(x: rect.minX, y: rect.maxY),
      corner: .bottomLeft,
      length: length,
      context: &context
    )
    drawCorner(
      at: CGPoint(x: rect.maxX, y: rect.maxY),
      corner: .bottomRight,
      length: length,
      context: &context
    )
  }

  private func drawCorner(
    at point: CGPoint,
    corner: InlineAreaResizeHandle,
    length: CGFloat,
    context: inout GraphicsContext
  ) {
    let thickness = InlineAreaResizeHandleChrome.thickness

    let horizontalRect: CGRect
    let verticalRect: CGRect

    switch corner {
    case .topLeft:
      horizontalRect = CGRect(x: point.x, y: point.y, width: length, height: thickness)
      verticalRect = CGRect(x: point.x, y: point.y, width: thickness, height: length)
    case .topRight:
      horizontalRect = CGRect(x: point.x - length, y: point.y, width: length, height: thickness)
      verticalRect = CGRect(x: point.x - thickness, y: point.y, width: thickness, height: length)
    case .bottomLeft:
      horizontalRect = CGRect(x: point.x, y: point.y - thickness, width: length, height: thickness)
      verticalRect = CGRect(x: point.x, y: point.y - length, width: thickness, height: length)
    case .bottomRight:
      horizontalRect = CGRect(x: point.x - length, y: point.y - thickness, width: length, height: thickness)
      verticalRect = CGRect(x: point.x - thickness, y: point.y - length, width: thickness, height: length)
    default:
      return
    }

    drawHandleBar(horizontalRect, context: &context)
    drawHandleBar(verticalRect, context: &context)
  }

  private func drawEdgeHandles(
    in rect: CGRect,
    cornerLength: CGFloat,
    context: inout GraphicsContext
  ) {
    let thickness = InlineAreaResizeHandleChrome.thickness
    let minimumGap: CGFloat = 12

    if rect.width >= cornerLength * 2 + minimumGap {
      let length = min(
        InlineAreaResizeHandleChrome.edgeLength,
        max(10, rect.width - cornerLength * 2 - 8)
      )
      let halfLength = length / 2
      drawHandleBar(
        CGRect(x: rect.midX - halfLength, y: rect.minY, width: length, height: thickness),
        context: &context
      )
      drawHandleBar(
        CGRect(x: rect.midX - halfLength, y: rect.maxY - thickness, width: length, height: thickness),
        context: &context
      )
    }

    if rect.height >= cornerLength * 2 + minimumGap {
      let length = min(
        InlineAreaResizeHandleChrome.edgeLength,
        max(10, rect.height - cornerLength * 2 - 8)
      )
      let halfLength = length / 2
      drawHandleBar(
        CGRect(x: rect.minX, y: rect.midY - halfLength, width: thickness, height: length),
        context: &context
      )
      drawHandleBar(
        CGRect(x: rect.maxX - thickness, y: rect.midY - halfLength, width: thickness, height: length),
        context: &context
      )
    }
  }

  private func drawHandleBar(_ rect: CGRect, context: inout GraphicsContext) {
    context.fill(
      Path(rect.offsetBy(dx: 0, dy: 1)),
      with: .color(.black.opacity(0.5))
    )
    context.fill(Path(rect), with: .color(.white))
  }
}

private struct InlineAreaResizeHandleHitTarget: View {
  let handle: InlineAreaResizeHandle

  var body: some View {
    Color.clear
      .frame(width: InlineAreaResizeHandleChrome.hitSize, height: InlineAreaResizeHandleChrome.hitSize)
      .contentShape(Rectangle())
      .onHover { hovering in
        if hovering {
          handle.cursor.set()
        } else {
          NSCursor.arrow.set()
        }
      }
  }
}

enum InlineAreaHorizontalSide: Equatable {
  case left
  case right
}

/// Where the vertical tool rail and its style panel sit around the selection.
struct InlineAreaControlPlacement: Equatable {
  /// Which side of the selection the rail is attached to.
  let railSide: InlineAreaHorizontalSide
  /// True when neither side had room and the rail floats inside the selection's right edge.
  let railIsInside: Bool
  let railCenter: CGPoint
  let propertiesCenter: CGPoint
}

private enum InlineAreaToolbarMetrics {
  // Larger than the shared recording toolbar so the inline rail is easy to hit.
  static let iconButtonSize: CGFloat = 36
  static let iconSize: CGFloat = 17
  static let buttonCornerRadius: CGFloat = ToolbarConstants.buttonCornerRadius
  static let toolbarCornerRadius: CGFloat = ToolbarConstants.toolbarCornerRadius
  static let itemSpacing: CGFloat = 2
  static let railPadding: CGFloat = 6
  static let dividerLength: CGFloat = 22
  static let hoverAnimation: Animation = ToolbarConstants.hoverAnimation
}

enum InlineAreaLayout {
  static let selectionGap: CGFloat = 12
  /// Space between the rail and its style panel.
  static let railPanelSpacing: CGFloat = 8
  static let screenPadding: CGFloat = 16
  static let minimumSelectionSize: CGFloat = 24
  /// Used until the rail and panel report their measured sizes.
  static let estimatedRailSize = CGSize(width: 50, height: 460)
  static let estimatedPropertiesSize = CGSize(width: 156, height: 220)
}

enum InlineAreaControlGeometry {
  /// Rail: right of the selection, else left of it, else inside its right edge.
  /// Panel: beside the rail on the side away from the selection, else the other side.
  /// Both top-align with the selection and are clamped to the usable screen area.
  static func placement(
    for rect: CGRect,
    containerSize: CGSize,
    railSize: CGSize,
    propertiesSize: CGSize,
    controlInsets: InlineAreaControlInsets
  ) -> InlineAreaControlPlacement {
    let minX = controlInsets.controlLeadingPadding
    let maxX = containerSize.width - controlInsets.controlTrailingPadding
    let gap = InlineAreaLayout.selectionGap

    let railSide: InlineAreaHorizontalSide
    let railIsInside: Bool
    let railMinX: CGFloat
    if rect.maxX + gap + railSize.width <= maxX {
      railSide = .right
      railIsInside = false
      railMinX = rect.maxX + gap
    } else if rect.minX - gap - railSize.width >= minX {
      railSide = .left
      railIsInside = false
      railMinX = rect.minX - gap - railSize.width
    } else {
      railSide = .right
      railIsInside = true
      railMinX = clamped(rect.maxX - gap - railSize.width, min: minX, max: maxX - railSize.width)
    }

    let railTop = clampedTop(rect.minY, height: railSize.height, containerSize: containerSize, controlInsets: controlInsets)
    let railCenter = CGPoint(x: railMinX + railSize.width / 2, y: railTop + railSize.height / 2)

    let spacing = InlineAreaLayout.railPanelSpacing
    let outwardIsRight = railIsInside ? false : railSide == .right
    let rightPanelMinX = railMinX + railSize.width + spacing
    let leftPanelMinX = railMinX - spacing - propertiesSize.width
    let rightFits = rightPanelMinX + propertiesSize.width <= maxX
    let leftFits = leftPanelMinX >= minX
    let panelMinX: CGFloat
    if outwardIsRight {
      panelMinX = rightFits || !leftFits ? rightPanelMinX : leftPanelMinX
    } else {
      panelMinX = leftFits || !rightFits ? leftPanelMinX : rightPanelMinX
    }
    let panelTop = clampedTop(railTop, height: propertiesSize.height, containerSize: containerSize, controlInsets: controlInsets)
    let propertiesCenter = CGPoint(
      x: clamped(panelMinX, min: minX, max: maxX - propertiesSize.width) + propertiesSize.width / 2,
      y: panelTop + propertiesSize.height / 2
    )

    return InlineAreaControlPlacement(
      railSide: railSide,
      railIsInside: railIsInside,
      railCenter: railCenter,
      propertiesCenter: propertiesCenter
    )
  }

  private static func clampedTop(
    _ preferredTop: CGFloat,
    height: CGFloat,
    containerSize: CGSize,
    controlInsets: InlineAreaControlInsets
  ) -> CGFloat {
    clamped(
      preferredTop,
      min: controlInsets.controlTopPadding,
      max: containerSize.height - controlInsets.controlBottomPadding - height
    )
  }

  private static func clamped(_ value: CGFloat, min minValue: CGFloat, max maxValue: CGFloat) -> CGFloat {
    guard minValue <= maxValue else { return minValue }
    return min(max(value, minValue), maxValue)
  }
}

private enum InlineAreaChrome {
  static let cornerRadius: CGFloat = InlineAreaToolbarMetrics.toolbarCornerRadius
  static let controlCornerRadius: CGFloat = InlineAreaToolbarMetrics.buttonCornerRadius
  static let controlSize: CGFloat = InlineAreaToolbarMetrics.iconButtonSize
  static let moveControlWidth: CGFloat = 72
  static let propertyControlHeight: CGFloat = 32
  static let propertyButtonWidth: CGFloat = 40
  static let swatchCellWidth: CGFloat = 40
  static let swatchGridWidth: CGFloat = swatchCellWidth * 3 + 4
  static let itemBackground = Color.primary.opacity(0.06)
  static let itemSelectedBackground = Color.primary.opacity(0.12)
  static let itemSelectedForeground = Color.primary
  static let itemSelectedBorder = Color.clear
  static let itemBorder = Color.clear
  static let divider = Color.primary.opacity(0.15)
  static let primaryText = Color.primary.opacity(0.86)
  static let secondaryText = Color.secondary.opacity(0.88)
  static let toolbarIconForeground = Color.primary.opacity(0.85)
  static let toolbarIconSelectedForeground = Color.primary
  static let toolbarIconInactiveToggleForeground = Color.primary.opacity(0.5)
  static let toolbarHoverBackground = Color.primary.opacity(0.10)
  static let toolSelectedBackground = Color.accentColor.opacity(0.16)
  static let toolSelectedForeground = Color.accentColor
  static let recordingAccent = Color(red: 0.90, green: 0.20, blue: 0.23)
}

/// 截图 / 录屏 switch at the top of the screen while selecting. Tab flips it too.
private struct InlineAreaCaptureModeSwitch: View {
  @ObservedObject var session: InlineAreaAnnotateSession

  static let height: CGFloat = 44

  var body: some View {
    HStack(spacing: 2) {
      segment(.screenshot, title: L10n.CaptureKind.screenshot, icon: "viewfinder")
      segment(.scrolling, title: L10n.Actions.scrollingCapture, icon: "arrow.up.and.down.text.horizontal")
      segment(.recording, title: L10n.CaptureKind.recording, icon: "record.circle")
      Text("Tab")
        .font(.system(size: 11, weight: .semibold))
        .foregroundColor(InlineAreaChrome.secondaryText)
        .padding(.horizontal, 6)
        .frame(height: 20)
        .background(
          RoundedRectangle(cornerRadius: 5, style: .continuous)
            .strokeBorder(InlineAreaChrome.divider, lineWidth: 1)
        )
        .padding(.horizontal, 6)
        .help(L10n.Common.withShortcut(L10n.CaptureKind.recording, "Tab"))
    }
    .padding(4)
    .frame(height: Self.height)
    .inlineAreaPanelChrome()
  }

  private func segment(_ mode: InlineAreaCaptureMode, title: String, icon: String) -> some View {
    let isSelected = session.captureMode == mode
    let fill: Color = isSelected
      ? (mode == .recording ? InlineAreaChrome.recordingAccent : Color.primary.opacity(0.86))
      : Color.clear
    return Button {
      session.captureMode = mode
    } label: {
      HStack(spacing: 6) {
        Image(systemName: icon)
          .font(.system(size: 14, weight: .semibold))
        Text(title)
          .font(.system(size: 13, weight: .semibold))
          .lineLimit(1)
      }
      .foregroundColor(
        isSelected
          ? (mode == .recording ? Color.white : Color(nsColor: .windowBackgroundColor))
          : InlineAreaChrome.primaryText
      )
      .padding(.horizontal, 14)
      .frame(height: Self.height - 8)
      .background(
        RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
          .fill(fill)
      )
      .contentShape(Rectangle())
    }
    .buttonStyle(.plain)
  }
}

private struct InlineAreaPanelBorder: View {
  @Environment(\.colorScheme) var colorScheme

  var body: some View {
    RoundedRectangle(cornerRadius: InlineAreaChrome.cornerRadius, style: .continuous)
      .strokeBorder(
        colorScheme == .dark ? Color.white.opacity(0.18) : Color.black.opacity(0.12),
        lineWidth: 1.0
      )
  }
}

private struct InlineAreaPanelBackgroundTint: View {
  @Environment(\.colorScheme) var colorScheme

  var body: some View {
    if colorScheme == .dark {
      Color.black.opacity(0.25)
    } else {
      Color.white.opacity(0.15)
    }
  }
}

private extension View {
  func inlineAreaPanelChrome() -> some View {
    background(InlineAreaPanelBackgroundTint())
      .background(InlineAreaHudMaterialBackground(cornerRadius: InlineAreaChrome.cornerRadius))
      .clipShape(RoundedRectangle(cornerRadius: InlineAreaChrome.cornerRadius, style: .continuous))
      .overlay(InlineAreaPanelBorder())
      .shadow(color: Color.black.opacity(0.35), radius: 18, x: 0, y: 8)
      .shadow(color: Color.black.opacity(0.18), radius: 3, x: 0, y: 1)
  }
}

private struct InlineAreaHudMaterialBackground: NSViewRepresentable {
  let cornerRadius: CGFloat

  func makeNSView(context _: Context) -> NSVisualEffectView {
    let view = NSVisualEffectView()
    configure(view)
    return view
  }

  func updateNSView(_ nsView: NSVisualEffectView, context _: Context) {
    configure(nsView)
  }

  private func configure(_ view: NSVisualEffectView) {
    view.material = .hudWindow
    view.state = .active
    view.blendingMode = .withinWindow
    view.wantsLayer = true
    view.layer?.cornerRadius = cornerRadius
    view.layer?.cornerCurve = .continuous
    view.layer?.masksToBounds = true

    // Explicitly set vibrancy appearance to match color scheme
    let isDark = ThemeManager.shared.systemAppearance == .dark
    view.appearance = NSAppearance(named: isDark ? .vibrantDark : .vibrantLight)
  }
}

private enum InlineAreaResizeCursor {
  static func diagonal(nwse: Bool) -> NSCursor {
    let size = NSSize(width: 16, height: 16)
    let image = NSImage(size: size)
    image.lockFocus()

    NSColor.clear.setFill()
    NSRect(origin: .zero, size: size).fill()
    NSColor.labelColor.setStroke()

    let path = NSBezierPath()
    path.lineWidth = 1.8
    path.lineCapStyle = .round

    if nwse {
      path.move(to: NSPoint(x: 3, y: 13))
      path.line(to: NSPoint(x: 13, y: 3))
      path.move(to: NSPoint(x: 3, y: 9))
      path.line(to: NSPoint(x: 3, y: 13))
      path.line(to: NSPoint(x: 7, y: 13))
      path.move(to: NSPoint(x: 9, y: 3))
      path.line(to: NSPoint(x: 13, y: 3))
      path.line(to: NSPoint(x: 13, y: 7))
    } else {
      path.move(to: NSPoint(x: 3, y: 3))
      path.line(to: NSPoint(x: 13, y: 13))
      path.move(to: NSPoint(x: 3, y: 7))
      path.line(to: NSPoint(x: 3, y: 3))
      path.line(to: NSPoint(x: 7, y: 3))
      path.move(to: NSPoint(x: 9, y: 13))
      path.line(to: NSPoint(x: 13, y: 13))
      path.line(to: NSPoint(x: 13, y: 9))
    }

    path.stroke()
    image.unlockFocus()
    return NSCursor(image: image, hotSpot: NSPoint(x: 8, y: 8))
  }
}

/// Vertical rail beside the selection: common tools, a More menu for the rest, then
/// undo / cancel / done.
private struct InlineAreaToolRail: View {
  @ObservedObject var session: InlineAreaAnnotateSession

  static let primaryTools: [AnnotationToolType] = [
    .rectangle, .oval, .arrow, .pencil, .text, .blur, .counter
  ]

  static var overflowTools: [AnnotationToolType] {
    AnnotationToolType.inlineAnnotateTools.filter { !primaryTools.contains($0) }
  }

  var body: some View {
    VStack(spacing: 0) {
      ForEach(Self.primaryTools, id: \.self) { tool in
        InlineAreaToolButton(tool: tool, selectedTool: session.state.selectedTool) {
          session.state.activateTool(tool)
        }
      }

      InlineAreaOverflowMenu(
        tools: Self.overflowTools,
        selectedTool: session.state.selectedTool,
        onSelectTool: { tool in
          session.state.activateTool(tool)
          if tool == .watermark {
            // No drag needed: cover the whole capture, then the panel's text field takes typing.
            session.state.placeFullImageWatermark()
          }
        },
        onPin: { Task { await session.finishAndPin() } }
      )
      .inlineAreaRailHitArea()

      InlineAreaDivider()

      InlineAreaIconButton(
        icon: "arrow.uturn.backward",
        tooltip: L10n.Common.withShortcut(L10n.Common.undo, "⌘Z"),
        isEnabled: session.state.canUndo
      ) {
        session.state.undo()
      }

      InlineAreaIconButton(icon: "xmark", tooltip: L10n.Common.withShortcut(L10n.Common.cancel, "Esc")) {
        session.cancel()
      }

      InlineAreaDoneButton {
        Task { await session.finish() }
      }
    }
    // Horizontal padding and inter-item spacing live inside each item's hit area.
    .padding(.vertical, InlineAreaToolbarMetrics.railPadding - InlineAreaToolbarMetrics.itemSpacing / 2)
    .inlineAreaPanelChrome()
  }
}

private extension View {
  /// Grows a rail item's hit area over the rail padding and the spacing to its neighbours,
  /// so there is no dead strip between or beside buttons. Visual size is unchanged.
  func inlineAreaRailHitArea() -> some View {
    padding(.horizontal, InlineAreaToolbarMetrics.railPadding)
      .padding(.vertical, InlineAreaToolbarMetrics.itemSpacing / 2)
      .contentShape(Rectangle())
  }

  /// Fires on mouse down instead of on release inside, so a press that drifts a few points
  /// before release still counts.
  func inlineAreaPressAction(isEnabled: Bool = true, _ action: @escaping () -> Void) -> some View {
    modifier(InlineAreaPressActionModifier(isEnabled: isEnabled, action: action))
  }
}

private struct InlineAreaPressActionModifier: ViewModifier {
  let isEnabled: Bool
  let action: () -> Void

  @State private var isPressed = false

  func body(content: Content) -> some View {
    content
      .gesture(
        DragGesture(minimumDistance: 0)
          .onChanged { _ in
            guard !isPressed else { return }
            isPressed = true
            if isEnabled { action() }
          }
          .onEnded { _ in isPressed = false }
      )
      .accessibilityAddTraits(.isButton)
      .accessibilityAction {
        if isEnabled { action() }
      }
  }
}

/// Reports a view's laid-out size into a binding so placement can use real sizes.
private struct InlineAreaSizeReader: View {
  @Binding var size: CGSize

  var body: some View {
    GeometryReader { proxy in
      Color.clear
        .onAppear { update(proxy.size) }
        .onChange(of: proxy.size) { update($0) }
    }
  }

  private func update(_ newSize: CGSize) {
    let rounded = CGSize(width: ceil(newSize.width), height: ceil(newSize.height))
    guard rounded.width > 0, rounded.height > 0,
          abs(rounded.width - size.width) > 0.5 || abs(rounded.height - size.height) > 0.5 else { return }
    size = rounded
  }
}

/// "More" button: the less common tools plus pin-to-screen. Shows the active overflow
/// tool's icon so the current tool stays visible even when it is not on the rail.
private struct InlineAreaOverflowMenu: View {
  let tools: [AnnotationToolType]
  let selectedTool: AnnotationToolType
  let onSelectTool: (AnnotationToolType) -> Void
  let onPin: () -> Void

  @State private var isHovering = false

  var body: some View {
    Menu {
      ForEach(tools, id: \.self) { tool in
        Button {
          onSelectTool(tool)
        } label: {
          Label(tool.displayName, systemImage: tool.icon)
        }
      }
      Divider()
      Button(action: onPin) {
        Label(L10n.PreferencesQuickAccess.pinToScreenAction, systemImage: "pin")
      }
    } label: {
      Image(systemName: activeOverflowTool?.icon ?? "ellipsis")
        .font(.system(size: InlineAreaToolbarMetrics.iconSize, weight: .medium))
        .foregroundColor(activeOverflowTool != nil ? InlineAreaChrome.toolSelectedForeground : InlineAreaChrome.toolbarIconForeground)
        .frame(width: InlineAreaChrome.controlSize, height: InlineAreaChrome.controlSize)
        .background(
          RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
            .fill(
              activeOverflowTool != nil
                ? InlineAreaChrome.toolSelectedBackground
                : (isHovering ? InlineAreaChrome.toolbarHoverBackground : Color.clear)
            )
        )
        .contentShape(RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous))
    }
    .menuStyle(.button)
    .buttonStyle(.plain)
    .menuIndicator(.hidden)
    .fixedSize()
    .help(activeOverflowTool?.displayName ?? L10n.Common.more)
    .onHover { isHovering = $0 }
    .animation(InlineAreaToolbarMetrics.hoverAnimation, value: isHovering)
  }

  private var activeOverflowTool: AnnotationToolType? {
    tools.contains(selectedTool) ? selectedTool : nil
  }
}

private struct InlineAreaDoneButton: View {
  let action: () -> Void

  @State private var isHovering = false

  var body: some View {
    Button(action: action) {
      Image(systemName: "checkmark")
        .font(.system(size: 15, weight: .bold))
        .foregroundColor(.white)
        .frame(width: InlineAreaChrome.controlSize, height: InlineAreaChrome.controlSize)
        .background(
          RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
            .fill(Color.accentColor.opacity(isHovering ? 0.85 : 1.0))
        )
        .inlineAreaRailHitArea()
    }
    .buttonStyle(.plain)
    .help(L10n.Common.withShortcut(L10n.Common.done, "⌘S / Enter"))
    .accessibilityLabel(L10n.Common.done)
    .onHover { isHovering = $0 }
    .animation(InlineAreaToolbarMetrics.hoverAnimation, value: isHovering)
  }
}

private struct InlineAreaToolButton: View {
  let tool: AnnotationToolType
  let selectedTool: AnnotationToolType
  let action: () -> Void

  @State private var isHovering = false

  var body: some View {
    Image(systemName: tool.icon)
      .font(.system(size: InlineAreaToolbarMetrics.iconSize, weight: .medium))
      .foregroundColor(isSelected ? InlineAreaChrome.toolSelectedForeground : .primary.opacity(isHovering ? 1.0 : 0.85))
      .frame(width: InlineAreaChrome.controlSize, height: InlineAreaChrome.controlSize)
      .background(buttonBackground)
      .inlineAreaRailHitArea()
      .inlineAreaPressAction(action)
      .accessibilityLabel(tool.displayName)
      .help(tool.displayName)
    .onHover { isHovering = $0 }
    .animation(InlineAreaToolbarMetrics.hoverAnimation, value: isHovering)
    .accessibilityAddTraits(isSelected ? .isSelected : [])
  }

  private var isSelected: Bool {
    selectedTool == tool
  }

  private var buttonBackground: some View {
    RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
      .fill(isSelected ? InlineAreaChrome.toolSelectedBackground : (isHovering ? InlineAreaChrome.toolbarHoverBackground : Color.clear))
  }
}

private struct InlineAreaIconButton: View {
  let icon: String
  let tooltip: String
  var isEnabled: Bool = true
  var isProminent: Bool = false
  let action: () -> Void

  @State private var isHovering = false

  var body: some View {
    Image(systemName: icon)
      .font(.system(size: InlineAreaToolbarMetrics.iconSize, weight: .medium))
      .foregroundColor(foregroundColor)
      .frame(width: InlineAreaChrome.controlSize, height: InlineAreaChrome.controlSize)
      .background(background)
      .opacity(isEnabled ? 1 : 0.42)
      .inlineAreaRailHitArea()
      .inlineAreaPressAction(isEnabled: isEnabled, action)
      .accessibilityLabel(tooltip)
      .help(tooltip)
    .onHover { isHovering = $0 }
    .animation(InlineAreaToolbarMetrics.hoverAnimation, value: isHovering)
  }

  private var foregroundColor: Color {
    .primary.opacity(isHovering || isProminent ? 1.0 : 0.85)
  }

  private var background: some View {
    RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
      .fill(isHovering && isEnabled ? Color.primary.opacity(0.10) : Color.clear)
  }
}

private struct InlineAreaDivider: View {
  var body: some View {
    Rectangle()
      .fill(InlineAreaChrome.divider)
      .frame(width: InlineAreaToolbarMetrics.dividerLength, height: 1)
      .padding(.vertical, 4 + InlineAreaToolbarMetrics.itemSpacing / 2)
  }
}

/// Vertical style panel beside the rail: color grid, then width / line style / corners,
/// then tool-specific options. Every common choice is one click.
private struct InlineAreaPropertiesPanel: View {
  @ObservedObject var state: AnnotateState

  /// The handful of colors people actually reach for, laid out flat so one click picks one.
  private let strokeColors: [Color] = [.red, .yellow, .green, .blue, .black, .white]
  private let fillColors: [Color] = [.clear, .red, .yellow, .green, .blue, .black, .white]
  private let textBackgroundColors: [Color] = [.clear, .white, .black, .yellow, .blue]

  private var strokeColorsForActiveTool: [Color] {
    state.quickPropertiesTool == .spotlight ? [.clear] + strokeColors : strokeColors
  }

  /// Blur and counter reuse the stroke width control as a "size" (blur cell 8/14/22 px,
  /// counter diameter 20/28/40 px), so they get their own small-to-large steps.
  private var strokeWidthPresets: [CGFloat] {
    switch state.quickPropertiesTool {
    case .blur: return [1, 4, 8]
    case .counter: return [AnnotateState.smallDefaultCounterSize, 4, 7]
    default: return [AnnotateState.thinDefaultStrokeWidth, 4, 8]
    }
  }

  private let fontSizePresets: [CGFloat] = [AnnotateState.smallDefaultFontSize, 20, 32]
  private let roundedCornerRadius: CGFloat = 12

  var body: some View {
    VStack(alignment: .leading, spacing: 8) {
      if state.quickPropertiesSupportsStrokeColor {
        InlineAreaSwatchRow(
          colors: strokeColorsForActiveTool,
          selection: state.quickStrokeColorBinding,
          tooltip: colorTitle
        )
      }

      if state.quickPropertiesSupportsFill {
        InlineAreaPropertySeparator()
        InlineAreaPropertyGroup(title: L10n.Common.fill) {
          InlineAreaSwatchRow(
            colors: fillColors,
            selection: state.quickFillColorBinding,
            tooltip: L10n.Common.fill
          )
        }
      }

      if state.quickPropertiesSupportsStrokeWidth {
        InlineAreaPropertySeparator()
        InlineAreaPresetButtons(
          values: strokeWidthPresets,
          selection: state.quickStrokeWidthBinding,
          tooltip: { "\(state.quickStrokeWidthLabel) \(Int($0))" }
        ) { index, _ in
          Circle()
            .frame(width: [5, 8, 12][index], height: [5, 8, 12][index])
        }
      }

      if state.quickPropertiesSupportsTextFontSize {
        InlineAreaPropertySeparator()
        InlineAreaPresetButtons(
          values: fontSizePresets,
          selection: state.quickTextFontSizeBinding,
          tooltip: { "\(L10n.Common.size) \(Int($0))" }
        ) { index, _ in
          Text("A")
            .font(.system(size: [11, 14, 18][index], weight: .semibold))
        }
      }

      if state.quickPropertiesSupportsLineStyle {
        InlineAreaPropertySeparator()
        InlineAreaLineStylePicker(selection: state.quickLineStyleBinding)
      }

      if state.quickPropertiesSupportsCornerRadius {
        InlineAreaPropertySeparator()
        InlineAreaPresetButtons(
          values: [0, roundedCornerRadius],
          selection: state.quickCornerRadiusBinding,
          matches: { current, value in value == 0 ? current < 0.5 : current >= 0.5 },
          tooltip: { "\(L10n.Common.corners) \(Int($0))" }
        ) { _, value in
          RoundedRectangle(cornerRadius: value == 0 ? 0 : 4, style: .continuous)
            .stroke(lineWidth: 1.6)
            .frame(width: 14, height: 12)
        }
      }

      if state.quickPropertiesSupportsTextBackground {
        InlineAreaPropertySeparator()
        InlineAreaSegmentedPicker(
          title: L10n.AnnotateUI.textStyle,
          items: TextPresentation.allCases,
          selection: Binding(
            get: { state.quickTextPresentation },
            set: { state.setTextPresentation($0) }
          ),
          icon: { $0.icon },
          tooltip: \.helpText
        )

        InlineAreaPropertyGroup(title: L10n.Common.background) {
          InlineAreaSwatchRow(
            colors: textBackgroundColors,
            selection: state.quickTextBackgroundBinding,
            tooltip: L10n.Common.background
          )
        }
      }

      if state.quickPropertiesSupportsBlurType {
        InlineAreaPropertySeparator()
        InlineAreaSegmentedPicker(
          title: L10n.AnnotateUI.blurType,
          items: BlurType.allCases,
          selection: state.quickBlurTypeBinding,
          icon: { $0.icon },
          tooltip: \.displayName
        )
      }

      if state.quickPropertiesSupportsArrowStyle {
        InlineAreaPropertySeparator()
        InlineAreaSegmentedPicker(
          title: L10n.Common.style,
          items: ArrowStyle.allCases,
          selection: state.quickArrowStyleBinding,
          icon: { $0.icon },
          isFlipped: { $0 == .curvedRight },
          tooltip: \.displayName
        )

        InlineAreaSegmentedPicker(
          title: L10n.Common.display,
          items: ArrowType.allCases,
          selection: state.quickArrowTypeBinding,
          icon: { $0.icon },
          isFlipped: { _ in state.arrowStyle == .curvedRight },
          tooltip: \.displayName
        )

        if state.quickPropertiesSupportsArrowBendDirection {
          InlineAreaArrowBendControl(
            bendDirection: state.quickArrowBendDirectionBinding
          )
        }

        if state.quickPropertiesSupportsArrowEndpoints {
          InlineAreaSegmentedPicker(
            title: L10n.AnnotateUI.arrowStartHead,
            items: ArrowEndpointStyle.allCases,
            selection: state.quickArrowStartHeadBinding,
            icon: { $0.icon },
            tooltip: \.displayName
          )

          InlineAreaSegmentedPicker(
            title: L10n.AnnotateUI.arrowEndHead,
            items: ArrowEndpointStyle.allCases,
            selection: state.quickArrowEndHeadBinding,
            icon: { $0.icon },
            tooltip: \.displayName
          )
        }
      }

      if state.quickPropertiesSupportsWatermark {
        InlineAreaPropertySeparator()
        InlineAreaTextFieldControl(title: L10n.Common.text, text: state.quickWatermarkTextBinding)

        InlineAreaSegmentedPicker(
          title: L10n.Common.style,
          items: WatermarkStyle.allCases,
          selection: state.quickWatermarkStyleBinding,
          icon: { $0.icon },
          tooltip: \.displayName
        )
      }

      if state.quickPropertiesSupportsWatermark {
        InlineAreaSliderControl(
          title: L10n.AnnotateUI.watermarkOpacity,
          icon: "circle.lefthalf.filled",
          value: state.quickWatermarkOpacityBinding,
          range: 0.05 ... 0.65,
          step: 0.01,
          displayText: "\(Int((state.quickWatermarkOpacityBinding.wrappedValue * 100).rounded()))%",
          onEditingChanged: state.setQuickPropertiesControlEditing
        )

        InlineAreaSliderControl(
          title: L10n.Common.rotation,
          icon: "rotate.right",
          value: state.quickWatermarkRotationBinding,
          range: -45 ... 45,
          step: 1,
          displayText: "\(Int(state.quickWatermarkRotationBinding.wrappedValue.rounded()))deg",
          onEditingChanged: state.setQuickPropertiesControlEditing
        )
      }
    }
    .padding(10)
    .inlineAreaPanelChrome()
  }

  private var colorTitle: String {
    state.quickPropertiesTool == .text ? L10n.Common.text : L10n.Common.color
  }

}

private struct InlineAreaPropertySeparator: View {
  var body: some View {
    Rectangle()
      .fill(InlineAreaChrome.divider)
      .frame(width: InlineAreaChrome.swatchGridWidth, height: 1)
  }
}

/// Color dots in a 3-column grid; one click selects. Selected dot gets a ring.
private struct InlineAreaSwatchRow: View {
  let colors: [Color]
  @Binding var selection: Color
  let tooltip: String

  private let columns = Array(
    repeating: GridItem(.fixed(InlineAreaChrome.swatchCellWidth), spacing: 2),
    count: 3
  )

  var body: some View {
    LazyVGrid(columns: columns, alignment: .leading, spacing: 2) {
      ForEach(Array(colors.enumerated()), id: \.offset) { _, color in
        let isSelected = AnnotateColorPaletteStore.colorsMatch(selection, color)
        Button {
          selection = color
        } label: {
          InlineAreaColorSwatch(color: color, isSelected: isSelected, size: 20)
            .frame(width: InlineAreaChrome.swatchCellWidth, height: InlineAreaChrome.propertyControlHeight)
            .background(
              RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
                .fill(isSelected ? InlineAreaChrome.itemSelectedBackground : Color.clear)
            )
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(tooltip)
      }
    }
  }
}

/// A few fixed values shown as buttons instead of a slider. A value counts as selected when
/// `matches` says so (default: within 0.5 of the current value).
private struct InlineAreaPresetButtons<LabelContent: View>: View {
  let values: [CGFloat]
  @Binding var selection: CGFloat
  var matches: (CGFloat, CGFloat) -> Bool = { current, value in abs(current - value) < 0.5 }
  let tooltip: (CGFloat) -> String
  @ViewBuilder let label: (Int, CGFloat) -> LabelContent

  var body: some View {
    HStack(spacing: 2) {
      ForEach(Array(values.enumerated()), id: \.offset) { index, value in
        let isSelected = matches(selection, value)
        Button {
          selection = value
        } label: {
          label(index, value)
            .foregroundColor(isSelected ? InlineAreaChrome.itemSelectedForeground : InlineAreaChrome.secondaryText)
            .frame(width: InlineAreaChrome.propertyButtonWidth, height: InlineAreaChrome.propertyControlHeight)
            .background(
              RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
                .fill(isSelected ? InlineAreaChrome.itemSelectedBackground : Color.clear)
            )
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(tooltip(value))
      }
    }
  }
}

private struct InlineAreaColorControl: View {
  let title: String
  @Binding var selectedColor: Color
  let colors: [Color]
  let role: AnnotateColorPaletteRole
  let popoverEdge: Edge

  @ObservedObject private var paletteStore = AnnotateColorPaletteStore.shared
  @State private var showsPopover = false

  var body: some View {
    InlineAreaPropertyGroup(title: title) {
      HStack(spacing: 5) {
        Button {
          showsPopover.toggle()
        } label: {
          HStack(spacing: 5) {
            InlineAreaColorSwatch(color: selectedColor, isSelected: false, size: 15)
            Image(systemName: "chevron.down")
              .font(.system(size: 8, weight: .bold))
              .foregroundColor(InlineAreaChrome.secondaryText)
          }
          .frame(width: 40, height: InlineAreaChrome.propertyControlHeight)
          .background(
            RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
              .fill(InlineAreaChrome.itemBackground)
          )
        }
        .buttonStyle(.plain)
        .help(title)
        .popover(isPresented: $showsPopover, arrowEdge: popoverEdge) {
          InlineAreaColorPopover(
            title: title,
            selectedColor: $selectedColor,
            colors: colors,
            role: role
          ) {
            showsPopover = false
          }
        }

        ForEach(Array(paletteStore.favoriteColors(for: role).prefix(3)), id: \.self) { color in
          Button {
            selectedColor = color
          } label: {
            InlineAreaColorSwatch(
              color: color,
              isSelected: AnnotateColorPaletteStore.colorsMatch(selectedColor, color),
              size: 15
            )
            .frame(width: 20, height: InlineAreaChrome.propertyControlHeight)
          }
          .buttonStyle(.plain)
          .help(L10n.Common.favorite)
          .annotateColorDraggable(color, sourceFavoriteRole: role)
        }
      }
    }
  }
}

private struct InlineAreaColorPopover: View {
  let title: String
  @Binding var selectedColor: Color
  let colors: [Color]
  let role: AnnotateColorPaletteRole
  let dismiss: () -> Void

  @ObservedObject private var paletteStore = AnnotateColorPaletteStore.shared
  @State private var draftCustomColor = Color.red
  @State private var activeDraftTarget: ColorDraftTarget?
  @State private var originalSelectedColor: Color?
  @State private var showsFavoriteSelectionPopover = false

  private enum ColorDraftTarget {
    case customPalette
    case favorite
  }

  private let columns = Array(repeating: GridItem(.fixed(24), spacing: 8), count: 5)

  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      Text(title)
        .font(Typography.labelMedium)
        .foregroundColor(.secondary)
        .lineLimit(1)

      let favorites = favoriteColors
      if !favorites.isEmpty {
        Text(L10n.Common.favorite)
          .font(Typography.labelSmall)
          .foregroundColor(.secondary)

        LazyVGrid(columns: columns, alignment: .leading, spacing: 8) {
          ForEach(favorites, id: \.self) { color in
            favoriteColorButton(color)
          }

          if canAddFavorite {
            favoriteDropSlot
          }
        }
      } else {
        Text(L10n.Common.favorite)
          .font(Typography.labelSmall)
          .foregroundColor(.secondary)

        favoriteEmptyDropTarget
      }

      Divider()

      Text(L10n.Common.colors)
        .font(Typography.labelSmall)
        .foregroundColor(.secondary)

      LazyVGrid(columns: columns, alignment: .leading, spacing: 8) {
        ForEach(colors, id: \.self) { color in
          paletteColorButton(color, overlayAction: nil, overlayHelp: "")
        }

        ForEach(paletteStore.customColors, id: \.self) { color in
          paletteColorButton(
            color,
            overlayAction: {
              paletteStore.removeColor(color)
            },
            overlayHelp: L10n.Common.deleteAction
          )
        }

        if activeDraftTarget == .customPalette {
          draftCustomColorButton
        }

        if activeDraftTarget != .customPalette {
          Button {
            beginCustomColorDraft()
          } label: {
            AnnotateAddColorSwatch(size: 22)
          }
          .buttonStyle(.plain)
          .help(L10n.Common.custom)
          .accessibilityLabel(L10n.Common.custom)
        }
      }

      if activeDraftTarget == .customPalette {
        colorPickerPanel
          .padding(.top, 2)
      }
    }
    .padding(12)
    .frame(width: 196, alignment: .leading)
    .onAppear {
      syncDraftColor(with: selectedColor)
    }
    .onChange(of: selectedColor) { color in
      syncDraftColor(with: color)
    }
    .onChange(of: favoriteColors.count) { count in
      if count >= AnnotateColorPaletteStore.maximumFavoriteColorCount {
        closeFavoriteSelectionPopover()
      }
    }
    .onDisappear {
      showsFavoriteSelectionPopover = false
      cancelCustomColorDraftIfNeeded(keepFavoriteSelectionPopoverOpen: false)
    }
  }

  private var favoriteColors: [Color] {
    paletteStore.favoriteColors(for: role)
  }

  private var canAddFavorite: Bool {
    favoriteColors.count < AnnotateColorPaletteStore.maximumFavoriteColorCount
  }

  private var favoriteVaultColors: [Color] {
    guard canAddFavorite else { return [] }

    return (colors + paletteStore.customColors).reduce(into: [Color]()) { result, color in
      guard !AnnotateColorPaletteStore.isClear(color),
            !paletteStore.isFavorite(color, for: role),
            !result.contains(where: { AnnotateColorPaletteStore.colorsMatch($0, color) })
      else {
        return
      }

      result.append(color)
    }
  }

  private var favoriteDropSlot: some View {
    InlineAreaFavoriteDropSlot(
      onTap: showFavoriteSelectionPopover
    ) { payload in
      handleFavoriteDrop(payload)
    }
    .popover(isPresented: $showsFavoriteSelectionPopover, arrowEdge: .trailing) {
      favoriteSelectionPopover
    }
  }

  private var favoriteEmptyDropTarget: some View {
    InlineAreaFavoriteEmptyDropTarget(
      onTap: showFavoriteSelectionPopover
    ) { payload in
      handleFavoriteDrop(payload)
    }
    .popover(isPresented: $showsFavoriteSelectionPopover, arrowEdge: .trailing) {
      favoriteSelectionPopover
    }
  }

  private var favoriteSelectionPopover: some View {
    VStack(alignment: .leading, spacing: 10) {
      Text(L10n.Common.colors)
        .font(Typography.labelSmall)
        .foregroundColor(.secondary)

      LazyVGrid(columns: columns, alignment: .leading, spacing: 8) {
        ForEach(favoriteVaultColors, id: \.self) { color in
          favoriteVaultColorButton(color)
        }

        if activeDraftTarget == .favorite {
          draftFavoriteColorButton
        }

        if activeDraftTarget != .favorite && canAddFavorite {
          Button {
            beginFavoriteColorDraft()
          } label: {
            AnnotateAddColorSwatch(size: 22)
          }
          .buttonStyle(.plain)
          .help(L10n.Common.custom)
          .accessibilityLabel(L10n.Common.custom)
        }
      }

      if activeDraftTarget == .favorite {
        colorPickerPanel
          .padding(.top, 2)
      }
    }
    .padding(12)
    .frame(width: 196, alignment: .leading)
    .onDisappear {
      if activeDraftTarget == .favorite {
        cancelColorDraft(keepFavoriteSelectionPopoverOpen: false)
      }
    }
  }

  private var draftFavoriteColorButton: some View {
    InlineAreaColorSwatch(
      color: draftCustomColor,
      isSelected: true,
      size: 22
    )
    .contentShape(Circle())
    .onTapGesture {
      selectedColor = draftCustomColor
    }
    .frame(width: 24, height: 24)
    .help(L10n.Common.custom)
  }

  private var draftCustomColorButton: some View {
    InlineAreaColorSwatch(
      color: draftCustomColor,
      isSelected: AnnotateColorPaletteStore.colorsMatch(selectedColor, draftCustomColor),
      size: 22
    )
    .contentShape(Circle())
    .onTapGesture {
      selectedColor = draftCustomColor
    }
    .frame(width: 24, height: 24)
    .help(L10n.Common.custom)
  }

  private var colorPickerPanel: some View {
    AnnotateCustomColorPickerPanel(
      selectedColor: $selectedColor,
      draftColor: $draftCustomColor,
      onCancel: {
        cancelColorDraft()
      },
      onApply: applyColorDraft
    )
  }

  private func favoriteVaultColorButton(_ color: Color) -> some View {
    InlineAreaPaletteColorButton(
      color: color,
      title: AnnotateColorPaletteStore.isClear(color) ? L10n.Common.none : title,
      isSelected: AnnotateColorPaletteStore.colorsMatch(selectedColor, color),
      sourceFavoriteRole: nil,
      overlayAction: nil,
      overlayHelp: "",
      onSelect: {
        addVaultColorToFavorites(color)
      }
    )
  }

  private func syncDraftColor(with color: Color) {
    guard !AnnotateColorPaletteStore.isClear(color) else { return }
    draftCustomColor = color
  }

  private func selectColorAndDismiss(_ color: Color) {
    originalSelectedColor = nil
    activeDraftTarget = nil
    showsFavoriteSelectionPopover = false
    selectedColor = color
    dismiss()
  }

  private func beginCustomColorDraft() {
    showsFavoriteSelectionPopover = false
    beginColorDraft(target: .customPalette)
  }

  private func showFavoriteSelectionPopover() {
    guard canAddFavorite else {
      closeFavoriteSelectionPopover()
      return
    }

    if activeDraftTarget == .customPalette {
      cancelColorDraft()
    }

    showsFavoriteSelectionPopover = true
  }

  private func beginFavoriteColorDraft() {
    guard canAddFavorite else {
      closeFavoriteSelectionPopover()
      return
    }

    beginColorDraft(target: .favorite)
  }

  private func beginColorDraft(target: ColorDraftTarget) {
    if activeDraftTarget != nil {
      cancelColorDraft()
    }

    originalSelectedColor = selectedColor
    syncDraftColor(with: selectedColor)
    selectedColor = draftCustomColor
    activeDraftTarget = target
  }

  private func applyColorDraft() {
    guard !AnnotateColorPaletteStore.isClear(draftCustomColor) else { return }

    let target = activeDraftTarget

    switch target {
    case .customPalette:
      paletteStore.addColor(draftCustomColor)
    case .favorite:
      guard canAddFavorite else {
        cancelColorDraft(keepFavoriteSelectionPopoverOpen: false)
        return
      }

      paletteStore.addColor(draftCustomColor)
      paletteStore.addFavorite(draftCustomColor, for: role)
    case nil:
      return
    }

    selectedColor = draftCustomColor
    originalSelectedColor = nil
    activeDraftTarget = nil
    if target == .favorite {
      showsFavoriteSelectionPopover = false
    }
  }

  private func cancelColorDraft(keepFavoriteSelectionPopoverOpen: Bool = true) {
    let target = activeDraftTarget
    let shouldKeepFavoriteSelectionPopover = target == .favorite && keepFavoriteSelectionPopoverOpen

    guard let originalSelectedColor else {
      activeDraftTarget = nil
      if target == .favorite {
        showsFavoriteSelectionPopover = shouldKeepFavoriteSelectionPopover
      }
      return
    }

    selectedColor = originalSelectedColor
    draftCustomColor = originalSelectedColor
    self.originalSelectedColor = nil
    activeDraftTarget = nil
    if target == .favorite {
      showsFavoriteSelectionPopover = shouldKeepFavoriteSelectionPopover
    }
  }

  private func cancelCustomColorDraftIfNeeded(keepFavoriteSelectionPopoverOpen: Bool = true) {
    guard activeDraftTarget != nil else { return }
    cancelColorDraft(keepFavoriteSelectionPopoverOpen: keepFavoriteSelectionPopoverOpen)
  }

  private func closeFavoriteSelectionPopover() {
    showsFavoriteSelectionPopover = false
    if activeDraftTarget == .favorite {
      cancelColorDraft(keepFavoriteSelectionPopoverOpen: false)
    }
  }

  private func addVaultColorToFavorites(_ color: Color) {
    guard canAddFavorite else {
      closeFavoriteSelectionPopover()
      return
    }

    originalSelectedColor = nil
    activeDraftTarget = nil
    paletteStore.addFavorite(color, for: role)
    selectedColor = color
    showsFavoriteSelectionPopover = false
  }

  private func favoriteColorButton(_ color: Color) -> some View {
    InlineAreaPaletteColorButton(
      color: color,
      title: AnnotateColorPaletteStore.isClear(color) ? L10n.Common.none : title,
      isSelected: AnnotateColorPaletteStore.colorsMatch(selectedColor, color),
      sourceFavoriteRole: role,
      overlayAction: {
        paletteStore.removeFavorite(color, for: role)
      },
      overlayHelp: L10n.Common.deleteAction,
      onDropPayload: { payload in
        handleFavoriteDrop(payload, targetColor: color)
      },
      onSelect: {
        selectColorAndDismiss(color)
      }
    )
  }

  private func paletteColorButton(
    _ color: Color,
    overlayAction: (() -> Void)?,
    overlayHelp: String
  ) -> some View {
    InlineAreaPaletteColorButton(
      color: color,
      title: AnnotateColorPaletteStore.isClear(color) ? L10n.Common.none : title,
      isSelected: AnnotateColorPaletteStore.colorsMatch(selectedColor, color),
      sourceFavoriteRole: nil,
      overlayAction: overlayAction,
      overlayHelp: overlayHelp,
      onSelect: {
        selectColorAndDismiss(color)
      }
    )
  }

  private func handleFavoriteDrop(_ payload: AnnotateColorDragPayload) {
    guard canAcceptFavoriteDrop(payload) else { return }

    paletteStore.acceptFavoriteDrop(
      payload,
      for: role
    )
    if !canAddFavorite {
      closeFavoriteSelectionPopover()
    }
  }

  private func handleFavoriteDrop(
    _ payload: AnnotateColorDragPayload,
    targetColor: Color
  ) {
    guard canAcceptFavoriteDrop(payload) else { return }

    paletteStore.acceptFavoriteDrop(
      payload,
      for: role,
      targetColor: targetColor
    )
    if !canAddFavorite {
      closeFavoriteSelectionPopover()
    }
  }

  private func canAcceptFavoriteDrop(_ payload: AnnotateColorDragPayload) -> Bool {
    paletteStore.isFavorite(payload.color, for: role) || canAddFavorite
  }
}

private struct InlineAreaPaletteColorButton: View {
  let color: Color
  let title: String
  let isSelected: Bool
  let sourceFavoriteRole: AnnotateColorPaletteRole?
  let overlayAction: (() -> Void)?
  let overlayHelp: String
  var onDropPayload: ((AnnotateColorDragPayload) -> Void)? = nil
  let onSelect: () -> Void

  var body: some View {
    if let onDropPayload {
      content
        .onDrop(of: AnnotateColorDragPayload.supportedContentTypes, isTargeted: $isDropTargeted) { providers in
          AnnotateColorDragPayload.load(from: providers) { payload in
            guard let payload else { return }
            onDropPayload(payload)
          }
        }
    } else {
      content
    }
  }

  @State private var isDropTargeted = false

  private var content: some View {
    ZStack(alignment: .topTrailing) {
      InlineAreaColorSwatch(
        color: color,
        isSelected: isSelected,
        size: 22
      )
      .contentShape(Circle())
      .onTapGesture(perform: onSelect)
      .help(title)
      .annotateColorDraggable(color, sourceFavoriteRole: sourceFavoriteRole)

      if let overlayAction {
        Button(action: overlayAction) {
          Image(systemName: "xmark.circle.fill")
            .font(.system(size: 11, weight: .semibold))
            .symbolRenderingMode(.palette)
            .foregroundStyle(Color.white, Color.secondary.opacity(0.9))
            .background(
              Circle()
                .fill(InlineAreaChrome.itemBackground)
                .frame(width: 8, height: 8)
            )
        }
        .buttonStyle(.plain)
        .offset(x: 5, y: -5)
        .help(overlayHelp)
      }

      if isDropTargeted {
        Circle()
          .stroke(Color.accentColor.opacity(0.75), lineWidth: 2)
          .frame(width: 28, height: 28)
      }
    }
    .frame(width: 24, height: 24)
  }
}

private struct InlineAreaFavoriteEmptyDropTarget: View {
  let onTap: () -> Void
  let onDropPayload: (AnnotateColorDragPayload) -> Void

  @State private var isTargeted = false

  var body: some View {
    HStack(spacing: 6) {
      Image(systemName: isTargeted ? "arrow.down" : "plus")
        .font(.system(size: 10, weight: .semibold))
        .foregroundColor(isTargeted ? .accentColor : .secondary)
        .frame(width: 24, height: 24)
        .background(Circle().fill(isTargeted ? Color.accentColor.opacity(0.1) : InlineAreaChrome.itemBackground.opacity(0.75)))
        .overlay(
          Circle()
            .stroke(
              isTargeted ? Color.accentColor.opacity(0.65) : Color.secondary.opacity(0.35),
              style: StrokeStyle(lineWidth: 1, dash: [3, 2])
            )
        )

      Text(L10n.Common.dragColorsHere)
        .font(Typography.labelSmall)
        .lineLimit(1)
    }
    .foregroundColor(isTargeted ? .accentColor : .secondary)
    .frame(maxWidth: .infinity, minHeight: 38, alignment: .leading)
    .contentShape(Rectangle())
    .help(L10n.Common.custom)
    .accessibilityLabel(L10n.Common.custom)
    .onTapGesture(perform: onTap)
    .accessibilityAddTraits(.isButton)
    .onDrop(of: AnnotateColorDragPayload.supportedContentTypes, isTargeted: $isTargeted) { providers in
      AnnotateColorDragPayload.load(from: providers) { payload in
        guard let payload else { return }
        onDropPayload(payload)
      }
    }
  }
}

private struct InlineAreaFavoriteDropSlot: View {
  let onTap: () -> Void
  let onDropPayload: (AnnotateColorDragPayload) -> Void

  @State private var isTargeted = false

  var body: some View {
    Image(systemName: isTargeted ? "arrow.down" : "plus")
      .font(.system(size: 9, weight: .semibold))
      .foregroundColor(isTargeted ? .accentColor : .secondary)
      .frame(width: 22, height: 22)
      .background(Circle().fill(InlineAreaChrome.itemBackground.opacity(0.75)))
      .overlay(
        Circle()
          .stroke(
            isTargeted ? Color.accentColor.opacity(0.65) : Color.secondary.opacity(0.35),
            style: StrokeStyle(lineWidth: 1, dash: [3, 2])
          )
      )
      .frame(width: 24, height: 24)
      .help(L10n.Common.custom)
      .contentShape(Circle())
      .onTapGesture(perform: onTap)
      .accessibilityLabel(L10n.Common.custom)
      .accessibilityAddTraits(.isButton)
      .onDrop(of: AnnotateColorDragPayload.supportedContentTypes, isTargeted: $isTargeted) { providers in
        AnnotateColorDragPayload.load(from: providers) { payload in
          guard let payload else { return }
          onDropPayload(payload)
        }
      }
  }
}

private struct InlineAreaColorSwatch: View {
  let color: Color
  let isSelected: Bool
  let size: CGFloat

  var body: some View {
    ZStack {
      Circle()
        .fill(AnnotateColorPaletteStore.isClear(color) ? Color.clear : color)
        .frame(width: size, height: size)
        .overlay(
          Circle()
            .strokeBorder(
              isSelected ? Color.accentColor : Color.primary.opacity(0.32),
              lineWidth: isSelected ? 2 : 1
            )
        )

      if AnnotateColorPaletteStore.isClear(color) {
        Image(systemName: "slash.circle")
          .font(.system(size: max(9, size * 0.5), weight: .semibold))
          .foregroundColor(InlineAreaChrome.secondaryText)
      }
    }
  }
}
private struct InlineAreaSegmentedPicker<Item: Identifiable & Equatable>: View {
  let title: String
  let items: [Item]
  @Binding var selection: Item
  let icon: (Item) -> String
  var isFlipped: ((Item) -> Bool)? = nil
  let tooltip: KeyPath<Item, String>

  var body: some View {
    InlineAreaPropertyGroup(title: title) {
      HStack(spacing: 4) {
        ForEach(items) { item in
          Button {
            selection = item
          } label: {
            Image(systemName: icon(item))
              .font(.system(size: 14, weight: .medium))
              .scaleEffect(x: 1, y: isFlipped?(item) == true ? -1 : 1)
              .foregroundColor(selection == item ? InlineAreaChrome.itemSelectedForeground : InlineAreaChrome.secondaryText)
              .frame(width: InlineAreaChrome.propertyButtonWidth, height: InlineAreaChrome.propertyControlHeight)
              .background(
                RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
                  .fill(selection == item ? InlineAreaChrome.itemSelectedBackground : InlineAreaChrome.itemBackground)
              )
              .overlay(
                RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
                  .stroke(selection == item ? InlineAreaChrome.itemSelectedBorder : InlineAreaChrome.itemBorder, lineWidth: 1)
              )
          }
          .buttonStyle(.plain)
          .help(item[keyPath: tooltip])
        }
      }
    }
  }
}


private struct InlineAreaArrowBendControl: View {
  @Binding var bendDirection: ArrowBendDirection

  var body: some View {
    InlineAreaPropertyGroup(title: L10n.AnnotateUI.arrowBend) {
      Button {
        bendDirection = bendDirection.toggled
      } label: {
        Image(systemName: bendDirection.icon)
          .font(.system(size: 14, weight: .medium))
          .foregroundColor(bendDirection == .alternate ? InlineAreaChrome.itemSelectedForeground : InlineAreaChrome.secondaryText)
          .frame(width: InlineAreaChrome.propertyButtonWidth, height: InlineAreaChrome.propertyControlHeight)
          .background(
            RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
              .fill(bendDirection == .alternate ? InlineAreaChrome.itemSelectedBackground : InlineAreaChrome.itemBackground)
          )
          .overlay(
            RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
              .stroke(bendDirection == .alternate ? InlineAreaChrome.itemSelectedBorder : InlineAreaChrome.itemBorder, lineWidth: 1)
          )
      }
      .buttonStyle(.plain)
      .help("\(L10n.AnnotateUI.flipArrowBend): \(bendDirection.displayName)")
      .accessibilityLabel(L10n.AnnotateUI.flipArrowBend)
    }
  }
}

private struct InlineAreaLineStylePicker: View {
  @Binding var selection: LineDashStyle

  var body: some View {
    // Solid and dashed cover nearly every use; dotted stays reachable from the full editor.
    HStack(spacing: 2) {
      ForEach([LineDashStyle.solid, .dashed]) { style in
        Button {
          selection = style
        } label: {
          LineStyleIcon(style: style)
            .foregroundColor(selection == style ? InlineAreaChrome.itemSelectedForeground : InlineAreaChrome.secondaryText)
            .frame(width: InlineAreaChrome.propertyButtonWidth, height: InlineAreaChrome.propertyControlHeight)
            .background(
              RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
                .fill(selection == style ? InlineAreaChrome.itemSelectedBackground : Color.clear)
            )
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(style.displayName)
      }
    }
  }
}

private struct InlineAreaSliderControl: View {
  let title: String
  let icon: String
  @Binding var value: CGFloat
  let range: ClosedRange<CGFloat>
  let step: CGFloat
  let displayText: String
  let onEditingChanged: (Bool) -> Void

  var body: some View {
    InlineAreaPropertyGroup(title: title) {
      HStack(spacing: 6) {
        Image(systemName: icon)
          .font(.system(size: 10, weight: .semibold))
          .foregroundColor(InlineAreaChrome.secondaryText)

        Slider(
          value: $value.stepped(by: step, in: range),
          in: range,
          onEditingChanged: onEditingChanged
        )
        .frame(width: 90)
        .controlSize(.small)

        Text(displayText)
          .font(.system(size: 10, weight: .medium))
          .foregroundColor(InlineAreaChrome.secondaryText)
          .lineLimit(1)
          .monospacedDigit()
          .frame(width: 34, alignment: .trailing)
      }
    }
  }
}

private struct InlineAreaTextFieldControl: View {
  let title: String
  @Binding var text: String

  /// Focused as soon as it appears, so a freshly placed watermark takes typing immediately.
  @FocusState private var isFocused: Bool

  var body: some View {
    InlineAreaPropertyGroup(title: title) {
      TextField(title, text: $text)
        .textFieldStyle(.plain)
        .font(.system(size: 13, weight: .medium))
        .foregroundColor(InlineAreaChrome.primaryText)
        .lineLimit(1)
        .focused($isFocused)
        .onAppear {
          DispatchQueue.main.async { isFocused = true }
        }
        .padding(.horizontal, 8)
        .frame(width: InlineAreaChrome.swatchGridWidth, height: InlineAreaChrome.propertyControlHeight)
        .background(
          RoundedRectangle(cornerRadius: InlineAreaChrome.controlCornerRadius, style: .continuous)
            .fill(InlineAreaChrome.itemBackground)
        )
    }
  }
}

private struct InlineAreaPropertyGroup<Content: View>: View {
  let title: String
  @ViewBuilder let content: Content

  var body: some View {
    VStack(alignment: .leading, spacing: 4) {
      Text(title)
        .font(.system(size: 10, weight: .semibold))
        .foregroundColor(InlineAreaChrome.secondaryText)
        .lineLimit(1)
        .minimumScaleFactor(0.82)
        .fixedSize(horizontal: true, vertical: false)

      content
    }
  }
}

