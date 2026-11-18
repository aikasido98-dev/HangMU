import 'package:flutter/foundation.dart';
import 'package:go_router/go_router.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../features/account/presentation/account_screen.dart';
import '../features/account/presentation/phone_change_screen.dart';
import '../features/account/presentation/sessions_screen.dart';
import '../features/auth/application/session.dart';
import '../features/auth/presentation/otp_screen.dart';
import '../features/auth/presentation/phone_screen.dart';
import '../features/auth/presentation/step_placeholder.dart';
import '../features/auth/presentation/welcome_screen.dart';
import '../features/onboarding/presentation/consents_screen.dart';
import '../features/onboarding/presentation/identity_screen.dart';
import '../features/onboarding/presentation/nickname_screen.dart';
import '../features/home/home_screen.dart';
import '../features/onboarding/presentation/owner_screen.dart';

part 'router.g.dart';

/// Where a stage belongs; null when [location] is already right (the redirect guard of ADR-008).
String? redirectFor(Stage stage, String location) {
  if (stage == Stage.signedOut) {
    return location == '/welcome' || location.startsWith('/auth/') ? null : '/welcome';
  }
  if (stage == Stage.home && location.startsWith('/account')) {
    return null;
  }
  final target = switch (stage) {
    Stage.home => '/home',
    Stage.confirmOwner => '/onboarding/confirm_owner',
    _ => '/onboarding/${stage.name}',
  };
  return location == target ? null : target;
}

/// go_router (ADR-008); the five-tab StatefulShellRoute arrives with the home of slice 04.
@Riverpod(keepAlive: true)
GoRouter router(Ref ref) {
  final changes = ValueNotifier(0);
  ref
    ..listen(sessionProvider, (_, _) => changes.value++)
    ..onDispose(changes.dispose);
  return GoRouter(
    initialLocation: '/welcome',
    refreshListenable: changes,
    redirect: (context, state) => redirectFor(ref.read(sessionProvider), state.matchedLocation),
    routes: [
      GoRoute(
        path: '/welcome',
        builder: (context, state) => WelcomeScreen(onStart: () => context.push('/auth/phone')),
      ),
      GoRoute(path: '/auth/phone', builder: (context, state) => const PhoneScreen()),
      GoRoute(path: '/auth/otp', builder: (context, state) => const OtpScreen()),
      GoRoute(path: '/onboarding/dob', builder: (context, state) => const IdentityScreen()),
      GoRoute(
        path: '/onboarding/consents',
        builder: (context, state) => const ConsentsScreen(),
      ),
      GoRoute(
        path: '/onboarding/nickname',
        builder: (context, state) => const NicknameScreen(),
      ),
      GoRoute(
        path: '/onboarding/confirm_owner',
        builder: (context, state) => const OwnerScreen(),
      ),
      GoRoute(
        path: '/onboarding/:step',
        builder: (context, state) => StepPlaceholder(state.pathParameters['step']!),
      ),
      GoRoute(path: '/home', builder: (context, state) => const HomeScreen()),
      GoRoute(path: '/account', builder: (context, state) => const AccountScreen()),
      GoRoute(
        path: '/account/phone',
        builder: (context, state) => const PhoneChangeScreen(),
      ),
      GoRoute(
        path: '/account/sessions',
        builder: (context, state) => const SessionsScreen(),
      ),
    ],
  );
}
