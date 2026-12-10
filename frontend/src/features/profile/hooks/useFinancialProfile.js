import { useState, useEffect, useCallback } from 'react';
import { profileService } from '../services/profileService';

export function useFinancialProfile() {
  const [profile, setProfile] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [profileData, dashboardData] = await Promise.all([
        profileService.getProfile().catch(() => null),
        profileService.getDashboard().catch(() => null),
      ]);
      setProfile(profileData);
      setDashboard(dashboardData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  const saveProfile = useCallback(
    async (payload) => {
      setSaving(true);
      setError(null);
      try {
        const updated = await profileService.updateProfile(payload);
        setProfile(updated);
        await fetchAll();
        return updated;
      } catch (err) {
        setError(err.message);
        throw err;
      } finally {
        setSaving(false);
      }
    },
    [fetchAll]
  );

  return { profile, dashboard, loading, saving, error, saveProfile, refresh: fetchAll };
}