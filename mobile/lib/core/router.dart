import 'package:go_router/go_router.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../features/auth/presentation/welcome_screen.dart';

part 'router.g.dart';

/// go_router (ADR-008); the five-tab StatefulShellRoute arrives with the home of slice 04.
@Riverpod(keepAlive: true)
GoRouter router(Ref ref) => GoRouter(
  initialLocation: '/welcome',
  routes: [GoRoute(path: '/welcome', builder: (context, state) => const WelcomeScreen())],
);
