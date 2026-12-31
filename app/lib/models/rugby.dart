/// The kind of rugby you're looking at: the same three as the website's top bar.
enum Rugby {
  international('International'),
  club('Club'),
  sevens('Sevens');

  const Rugby(this.label);
  final String label;

  /// The saved choice, or International when there's none (or one this version doesn't know).
  static Rugby fromName(String? n) => values.firstWhere((r) => r.name == n, orElse: () => international);
}
