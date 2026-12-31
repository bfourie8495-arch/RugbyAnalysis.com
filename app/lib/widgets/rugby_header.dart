import 'package:flutter/material.dart';

import '../models/rugby.dart';
import '../state/app_controller.dart';
import '../theme.dart';
import 'common.dart';

/// The top of Matchday and Tournaments, laid out like the website's top bar: the name with Men / Women
/// beside it, then International / Club / Sevens. Both choices are shared, so the two tabs always agree.
class RugbyHeader extends StatelessWidget {
  const RugbyHeader({super.key});

  @override
  Widget build(BuildContext context) {
    final c = AppScope.of(context);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Row(children: [
        const BrandMark(size: 32),
        const SizedBox(width: 9),
        // On a narrow phone the name shrinks a little rather than pushing the switch off the screen.
        Expanded(
          child: FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerLeft,
            child: Text('RugbyAnalysis', style: displayStyle(19)),
          ),
        ),
        const SizedBox(width: 10),
        GenderSwitch(value: c.gender, onChanged: c.setGender),
      ]),
      const SizedBox(height: 8),
      RugbySwitch(value: c.rugby, onChanged: c.setRugby),
    ]);
  }
}

/// International / Club / Sevens. Styled like [GenderSwitch].
class RugbySwitch extends StatelessWidget {
  const RugbySwitch({super.key, required this.value, required this.onChanged});

  final Rugby value;
  final ValueChanged<Rugby> onChanged;

  @override
  Widget build(BuildContext context) {
    return SegmentedButton<Rugby>(
      segments: [
        for (final r in Rugby.values)
          // 'International' is a tight fit in a third of a small phone, so it may shrink to stay on one line.
          ButtonSegment(value: r, label: FittedBox(fit: BoxFit.scaleDown, child: Text(r.label, maxLines: 1, softWrap: false))),
      ],
      selected: {value},
      showSelectedIcon: false,
      onSelectionChanged: (s) => onChanged(s.first),
      style: ButtonStyle(
        backgroundColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? RaColors.ink : RaColors.card),
        foregroundColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? RaColors.onGold : RaColors.muted),
        side: const WidgetStatePropertyAll(BorderSide(color: RaColors.line2)),
        textStyle: const WidgetStatePropertyAll(TextStyle(fontWeight: FontWeight.w700, fontFamily: body)),
        padding: const WidgetStatePropertyAll(EdgeInsets.symmetric(horizontal: 6)),
        minimumSize: const WidgetStatePropertyAll(Size(0, tapSize)),
      ),
    );
  }
}
