import 'package:flutter/material.dart';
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
import '../features/community/presentation/community_screen.dart';
import '../features/community/presentation/compose_screen.dart';
import '../features/community/presentation/post_screen.dart';
import '../features/community/presentation/replies_screen.dart';
import '../features/home/home_screen.dart';
import '../features/onboarding/presentation/consents_screen.dart';
import '../features/onboarding/presentation/identity_screen.dart';
import '../features/onboarding/presentation/nickname_screen.dart';
import '../features/onboarding/presentation/owner_screen.dart';
import '../features/profile/presentation/appearance_screen.dart';
import '../features/profile/presentation/edit_profile_screen.dart';
import '../features/profile/presentation/follow_lists_screen.dart';
import '../features/profile/presentation/member_profile_screen.dart';
import '../features/profile/presentation/my_profile_screen.dart';
import '../features/profile/presentation/privacy_screen.dart';
import '../features/profile/presentation/settings_screen.dart';
import '../features/shell/tabs.dart';

part 'router.g.dart';

/// Where a stage belongs; null when [location] is already right (the redirect guard of ADR-008).
/// A member who finished onboarding may go anywhere but the sign-in and onboarding screens.
String? redirectFor(Stage stage, String location) {
  if (stage == Stage.signedOut) {
    return location == '/welcome' || location.startsWith('/auth/') ? null : '/welcome';
  }
  if (stage == Stage.home) {
    final before = location == '/welcome' || location.startsWith(RegExp('/(auth|onboarding)/'));
    return before ? '/home' : null;
  }
  final target = switch (stage) {
    Stage.confirmOwner => '/onboarding/confirm_owner',
    _ => '/onboarding/${stage.name}',
  };
  return location == target ? null : target;
}

final _root = GlobalKey<NavigatorState>();

/// go_router (ADR-008). The tab bar holds the tabs whose screens exist (DEC-064 item 14): Home,
/// Community and Profile; Match and AI join with slices 08 and 13. Each tab keeps its own stack
/// (HM-NAV-002).
@Riverpod(keepAlive: true)
GoRouter router(Ref ref) {
  final changes = ValueNotifier(0);
  ref
    ..listen(sessionProvider, (_, _) => changes.value++)
    ..onDispose(changes.dispose);
  return GoRouter(
    navigatorKey: _root,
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
      GoRoute(path: '/onboarding/consents', builder: (context, state) => const ConsentsScreen()),
      GoRoute(path: '/onboarding/nickname', builder: (context, state) => const NicknameScreen()),
      GoRoute(path: '/onboarding/confirm_owner', builder: (context, state) => const OwnerScreen()),
      GoRoute(
        path: '/onboarding/:step',
        builder: (context, state) => StepPlaceholder(state.pathParameters['step']!),
      ),
      GoRoute(
        path: '/u/:id',
        builder: (context, state) => MemberProfileScreen(state.pathParameters['id']!),
        routes: [
          GoRoute(
            path: 'followers',
            builder: (context, state) =>
                FollowListsScreen(state.pathParameters['id']!, following: false),
          ),
          GoRoute(
            path: 'following',
            builder: (context, state) =>
                FollowListsScreen(state.pathParameters['id']!, following: true),
          ),
        ],
      ),
      // Full screen over the tabs (HM-NAV-001); `/post/{id}` is the shared link (HM-COMM-101).
      GoRoute(path: '/compose', builder: (context, state) => const ComposeScreen()),
      GoRoute(
        path: '/post/:id',
        builder: (context, state) => PostScreen(state.pathParameters['id']!),
        routes: [
          GoRoute(
            path: 'edit',
            builder: (context, state) => ComposeScreen(
              postId: state.pathParameters['id'],
              openAfter: state.uri.queryParameters['open'] == '1',
            ),
          ),
          GoRoute(
            path: 'c/:commentId',
            builder: (context, state) => RepliesScreen(
              state.pathParameters['id']!,
              state.pathParameters['commentId']!,
              reply: state.uri.queryParameters['reply'] == '1',
            ),
          ),
        ],
      ),
      StatefulShellRoute.indexedStack(
        builder: (context, state, shell) => Tabs(shell),
        branches: [
          StatefulShellBranch(
            routes: [GoRoute(path: '/home', builder: (context, state) => const HomeScreen())],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(path: '/community', builder: (context, state) => const CommunityScreen()),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/profile',
                builder: (context, state) => const MyProfileScreen(),
                routes: [
                  GoRoute(
                    path: 'edit',
                    parentNavigatorKey: _root, // full screen: no tab bar while editing
                    builder: (context, state) => const EditProfileScreen(),
                  ),
                ],
              ),
              GoRoute(
                path: '/settings',
                builder: (context, state) => const SettingsScreen(),
                routes: [
                  GoRoute(
                    path: 'account',
                    builder: (context, state) => const AccountScreen(),
                    routes: [
                      GoRoute(
                        path: 'phone',
                        builder: (context, state) => const PhoneChangeScreen(),
                      ),
                    ],
                  ),
                  GoRoute(path: 'sessions', builder: (context, state) => const SessionsScreen()),
                  GoRoute(path: 'privacy', builder: (context, state) => const PrivacyScreen()),
                  GoRoute(
                    path: 'appearance',
                    builder: (context, state) => const AppearanceScreen(),
                  ),
                ],
              ),
            ],
          ),
        ],
      ),
    ],
  );
}
