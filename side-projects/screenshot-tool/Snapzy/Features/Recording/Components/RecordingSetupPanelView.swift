//
//  RecordingSetupPanelView.swift
//  Snapzy
//
//  Vertical pre-record panel shown beside the selected region:
//  Video / GIF, the common capture toggles, and one Record button.
//  Less common settings stay in the options popover.
//

import SwiftUI

struct RecordingSetupPanelView: View {
  @ObservedObject var state: RecordingToolbarState
  let onRecord: () -> Void
  let onCancel: () -> Void

  static let width: CGFloat = 232
  static let recordingRed = Color(red: 0.90, green: 0.20, blue: 0.23)

  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      HStack(spacing: 6) {
        outputModePicker
        Button(action: onCancel) {
          Image(systemName: "xmark")
            .font(.system(size: 12, weight: .semibold))
            .foregroundColor(.secondary)
            .frame(width: 30, height: 30)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(L10n.Common.withShortcut(L10n.RecordingToolbar.cancelRecording, "Esc"))
        .accessibilityLabel(L10n.RecordingToolbar.cancelRecording)
      }

      VStack(spacing: 0) {
        toggleRow(
          icon: "speaker.wave.2",
          title: L10n.RecordingToolbar.systemAudio,
          isOn: persisted(\.captureAudio, key: PreferencesKeys.recordingCaptureAudio)
        )
        toggleRow(
          icon: "mic",
          title: L10n.RecordingToolbar.microphoneInput,
          isOn: persisted(\.captureMicrophone, key: PreferencesKeys.recordingCaptureMicrophone)
        )
        toggleRow(
          icon: "cursorarrow.click",
          title: L10n.RecordingToolbar.highlightClicks,
          isOn: persisted(\.highlightClicks, key: PreferencesKeys.recordingHighlightClicks)
        )
        toggleRow(
          icon: "keyboard",
          title: L10n.RecordingToolbar.showKeystrokes,
          isOn: persisted(\.showKeystrokes, key: PreferencesKeys.recordingShowKeystrokes)
        )
      }

      Button(action: onRecord) {
        HStack(spacing: 8) {
          Circle()
            .fill(Color.white)
            .frame(width: 11, height: 11)
          Text(L10n.RecordingToolbar.record)
            .font(.system(size: 15, weight: .semibold))
        }
        .foregroundColor(.white)
        .frame(maxWidth: .infinity, minHeight: 42)
        .background(
          RoundedRectangle(cornerRadius: 11, style: .continuous)
            .fill(Self.recordingRed.opacity(state.isPreparingToRecord ? 0.6 : 1))
        )
        .contentShape(Rectangle())
      }
      .buttonStyle(.plain)
      .disabled(state.isPreparingToRecord)
      .help(L10n.Common.withShortcut(L10n.RecordingToolbar.startRecordingAs(state.outputMode.displayName), "Enter"))
      .keyboardShortcut(.defaultAction)

      ToolbarOptionsMenu(state: state)
        .frame(maxWidth: .infinity)
    }
    .padding(12)
    .frame(width: Self.width)
    .accessibilityElement(children: .contain)
    .accessibilityLabel(L10n.RecordingToolbar.toolbarAccessibility)
  }

  private var outputModePicker: some View {
    HStack(spacing: 2) {
      ForEach(RecordingOutputMode.allCases, id: \.self) { mode in
        let isSelected = state.outputMode == mode
        Button {
          state.outputMode = mode
          UserDefaults.standard.set(mode.rawValue, forKey: PreferencesKeys.recordingOutputMode)
        } label: {
          Text(mode.displayName)
            .font(.system(size: 13, weight: .semibold))
            .foregroundColor(isSelected ? .primary : .secondary)
            .frame(maxWidth: .infinity, minHeight: 28)
            .background(
              RoundedRectangle(cornerRadius: 7, style: .continuous)
                .fill(isSelected ? Color(nsColor: .controlBackgroundColor) : Color.clear)
                .shadow(color: .black.opacity(isSelected ? 0.14 : 0), radius: 1, y: 1)
            )
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
      }
    }
    .padding(3)
    .background(RoundedRectangle(cornerRadius: 10, style: .continuous).fill(Color.primary.opacity(0.07)))
  }

  private func toggleRow(icon: String, title: String, isOn: Binding<Bool>) -> some View {
    HStack(spacing: 10) {
      Image(systemName: icon)
        .font(.system(size: 14, weight: .medium))
        .foregroundColor(.secondary)
        .frame(width: 20)
      Text(title)
        .font(.system(size: 13))
        .lineLimit(1)
      Spacer(minLength: 8)
      Toggle("", isOn: isOn)
        .toggleStyle(.switch)
        .controlSize(.small)
        .labelsHidden()
    }
    .frame(height: 36)
    .padding(.horizontal, 2)
  }

  /// Binds a toolbar option and remembers it for the next recording.
  private func persisted(_ keyPath: ReferenceWritableKeyPath<RecordingToolbarState, Bool>, key: String) -> Binding<Bool> {
    Binding(
      get: { state[keyPath: keyPath] },
      set: { newValue in
        state[keyPath: keyPath] = newValue
        UserDefaults.standard.set(newValue, forKey: key)
      }
    )
  }
}
