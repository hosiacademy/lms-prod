// lib/src/presentation/pages/learnerships/providers/learnership_data_provider.dart
import 'dart:async';
import 'package:flutter/foundation.dart';
import '../../../../data/models/learnership.dart';
import '../../../../core/api/api_client.dart';

class LearnershipState {
  final List<Learnership> learnerships;
  final List<Learnership> upcoming;
  final List<Learnership> enrollmentOpen;
  final String selectedSpecialization;
  final String? selectedCountry;
  final String? selectedCity;
  final List<String> countries;
  final List<String> cities;
  final String searchQuery;
  final bool isLoading;
  final String? error;

  LearnershipState({
    required this.learnerships,
    required this.upcoming,
    required this.enrollmentOpen,
    required this.selectedSpecialization,
    this.selectedCountry,
    this.selectedCity,
    required this.countries,
    required this.cities,
    required this.searchQuery,
    required this.isLoading,
    this.error,
  });

  LearnershipState copyWith({
    List<Learnership>? learnerships,
    List<Learnership>? upcoming,
    List<Learnership>? enrollmentOpen,
    String? selectedSpecialization,
    String? selectedCountry,
    String? selectedCity,
    List<String>? countries,
    List<String>? cities,
    String? searchQuery,
    bool? isLoading,
    String? error,
  }) {
    return LearnershipState(
      learnerships: learnerships ?? this.learnerships,
      upcoming: upcoming ?? this.upcoming,
      enrollmentOpen: enrollmentOpen ?? this.enrollmentOpen,
      selectedSpecialization:
          selectedSpecialization ?? this.selectedSpecialization,
      selectedCountry: selectedCountry ?? this.selectedCountry,
      selectedCity: selectedCity ?? this.selectedCity,
      countries: countries ?? this.countries,
      cities: cities ?? this.cities,
      searchQuery: searchQuery ?? this.searchQuery,
      isLoading: isLoading ?? this.isLoading,
      error: error ?? this.error,
    );
  }
}

class LearnershipDataProvider {
  final ValueNotifier<LearnershipState> stateNotifier;
  List<Learnership> _allLearnerships = [];
  final String? _categoryFilter; // Optional category filter

  LearnershipDataProvider({String? initialSpecialization, String? categoryFilter})
      : _categoryFilter = categoryFilter,
        stateNotifier = ValueNotifier(LearnershipState(
          learnerships: [],
          upcoming: [],
          enrollmentOpen: [],
          selectedSpecialization: initialSpecialization ?? 'all',
          countries: [],
          cities: [],
          searchQuery: '',
          isLoading: true,
        ));

  LearnershipState get state => stateNotifier.value;

  void dispose() {
    stateNotifier.dispose();
  }

  Future<void> loadLearnerships() async {
    _updateState(isLoading: true, error: null);

    try {
      // Use a 15-second timeout to fail fast if the backend is slow/unreachable
      final learnerships = await ApiClient.getLearnerships(
        category: _categoryFilter,
      ).timeout(const Duration(seconds: 15));

      _allLearnerships = learnerships;

      // Extract unique countries and cities
      final countries = <String>{};
      final cities = <String>{};

      for (final learnership in learnerships) {
        if (learnership.country != null) countries.add(learnership.country!);
        if (learnership.city != null) cities.add(learnership.city!);
      }

      _updateState(
        learnerships: learnerships,
        countries: countries.toList()..sort(),
        cities: cities.toList()..sort(),
        isLoading: false,
      );

      _applyFilters();
    } on TimeoutException catch (_) {
      _updateState(
        isLoading: false,
        error:
            'Learnerships could not be loaded — server is taking too long. Please try again.',
      );
    } catch (e) {
      _updateState(
        isLoading: false,
        error:
            'Unable to load learnerships. Please check your connection and try again.',
      );
    }
  }

  void setSpecialization(String specialization) {
    _updateState(selectedSpecialization: specialization);
    _applyFilters();
  }

  void setCountry(String? country) {
    _updateState(selectedCountry: country, selectedCity: null);
    _applyFilters();
  }

  void setCity(String? city) {
    _updateState(selectedCity: city);
    _applyFilters();
  }

  void setSearchQuery(String query) {
    _updateState(searchQuery: query);
    _applyFilters();
  }

  void _applyFilters() {
    var filtered = List<Learnership>.from(_allLearnerships);

    // Filter by specialization with improved matching logic
    if (state.selectedSpecialization != 'all') {
      filtered = filtered.where((l) {
        final spec = l.specialization.toLowerCase();
        final category = l.category?.toLowerCase() ?? '';
        final selected = state.selectedSpecialization.toLowerCase();
        // Match specialization type based on filter
        switch (selected) {
          case 'ai_dev':
          case 'ai dev':
            return spec.contains('ai') ||
                spec.contains('intelligence') ||
                spec.contains('machine') ||
                (l.role?.toLowerCase().contains('ai') ?? false) ||
                (l.role?.toLowerCase().contains('ml') ?? false);

          case 'cloud':
            return spec.contains('cloud') ||
                (l.role?.toLowerCase().contains('cloud') ?? false);

          case 'data_science':
          case 'data science':
            return spec.contains('data') ||
                (l.role?.toLowerCase().contains('data') ?? false);

          case 'security':
            return spec.contains('security') ||
                (l.role?.toLowerCase().contains('security') ?? false);

          default:
            // Fallback to contains check
            return spec.contains(selected) ||
                category.contains(selected) ||
                (l.role?.toLowerCase().contains(selected) ?? false);
        }
      }).toList();
    }

    // Filter by country
    if (state.selectedCountry != null) {
      filtered =
          filtered.where((l) => l.country == state.selectedCountry).toList();
    }

    // Filter by city
    if (state.selectedCity != null) {
      filtered = filtered.where((l) => l.city == state.selectedCity).toList();
    }

    // Filter by search query
    if (state.searchQuery.isNotEmpty) {
      final query = state.searchQuery.toLowerCase();
      filtered = filtered.where((l) {
        return l.title.toLowerCase().contains(query) ||
            l.specialization.toLowerCase().contains(query) ||
            (l.role?.toLowerCase().contains(query) ?? false) ||
            (l.description?.toLowerCase().contains(query) ?? false) ||
            (l.focus?.toLowerCase().contains(query) ?? false);
      }).toList();
    }

    // Separate upcoming and enrollment open
    final upcoming = filtered.where((l) => l.isUpcoming).toList();
    final enrollmentOpen = filtered.where((l) => l.isEnrollmentOpen).toList();

    _updateState(
      learnerships: filtered,
      upcoming: upcoming,
      enrollmentOpen: enrollmentOpen,
    );
  }

  void refresh() {
    loadLearnerships();
  }

  void _updateState({
    List<Learnership>? learnerships,
    List<Learnership>? upcoming,
    List<Learnership>? enrollmentOpen,
    String? selectedSpecialization,
    String? selectedCountry,
    String? selectedCity,
    List<String>? countries,
    List<String>? cities,
    String? searchQuery,
    bool? isLoading,
    String? error,
  }) {
    stateNotifier.value = state.copyWith(
      learnerships: learnerships,
      upcoming: upcoming,
      enrollmentOpen: enrollmentOpen,
      selectedSpecialization: selectedSpecialization,
      selectedCountry: selectedCountry,
      selectedCity: selectedCity,
      countries: countries,
      cities: cities,
      searchQuery: searchQuery,
      isLoading: isLoading,
      error: error,
    );
  }
}
