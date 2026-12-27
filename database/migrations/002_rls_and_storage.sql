-- ============================================================================
-- LUVIO DATABASE MIGRATION 002: ROW LEVEL SECURITY (RLS) & STORAGE POLICIES
-- Target: Supabase PostgreSQL 15+
-- ============================================================================

-- Helper: check if current authenticated user is an admin
CREATE OR REPLACE FUNCTION public.is_admin()
RETURNS BOOLEAN
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT EXISTS (
    SELECT 1 FROM public.profiles
    WHERE id = auth.uid() AND role = 'admin' AND account_status = 'active'
  );
$$;

-- Helper: check if two users are blocked in either direction
CREATE OR REPLACE FUNCTION public.is_blocked_between(a UUID, b UUID)
RETURNS BOOLEAN
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT EXISTS (
    SELECT 1 FROM public.blocks
    WHERE (blocker_id = a AND blocked_id = b)
       OR (blocker_id = b AND blocked_id = a)
  );
$$;

-- Enable RLS on every table
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profile_photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.interests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_interests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.likes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.matches ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.conversation_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.message_attachments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.blocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.verification_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_activity ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.call_sessions ENABLE ROW LEVEL SECURITY;

-- 1. profiles
CREATE POLICY "profiles_select_visible" ON public.profiles FOR SELECT USING (
  id = auth.uid()
  OR public.is_admin()
  OR (
    account_status = 'active'
    AND profile_visibility = 'public'
    AND NOT public.is_blocked_between(auth.uid(), id)
  )
);
CREATE POLICY "profiles_insert_own" ON public.profiles FOR INSERT WITH CHECK (id = auth.uid() AND role = 'user');
CREATE POLICY "profiles_update_own" ON public.profiles FOR UPDATE USING (id = auth.uid() OR public.is_admin())
  WITH CHECK (id = auth.uid() AND role = (SELECT role FROM public.profiles WHERE id = auth.uid()) OR public.is_admin());

-- 2. profile_photos
CREATE POLICY "photos_select_approved_or_own" ON public.profile_photos FOR SELECT USING (
  user_id = auth.uid() OR public.is_admin() OR moderation_status = 'approved'
);
CREATE POLICY "photos_manage_own" ON public.profile_photos FOR ALL USING (user_id = auth.uid() OR public.is_admin());

-- 3. user_preferences
CREATE POLICY "prefs_own" ON public.user_preferences FOR ALL USING (user_id = auth.uid() OR public.is_admin());

-- 4. interests (public read catalog)
CREATE POLICY "interests_read_all" ON public.interests FOR SELECT USING (TRUE);
CREATE POLICY "interests_admin_write" ON public.interests FOR ALL USING (public.is_admin());

-- 5. user_interests
CREATE POLICY "user_interests_read" ON public.user_interests FOR SELECT USING (TRUE);
CREATE POLICY "user_interests_manage_own" ON public.user_interests FOR ALL USING (user_id = auth.uid() OR public.is_admin());

-- 6. likes
CREATE POLICY "likes_select_own" ON public.likes FOR SELECT USING (
  liker_id = auth.uid() OR liked_id = auth.uid() OR public.is_admin()
);
CREATE POLICY "likes_insert_own" ON public.likes FOR INSERT WITH CHECK (liker_id = auth.uid());
CREATE POLICY "likes_update_own" ON public.likes FOR UPDATE USING (liker_id = auth.uid());

-- 7. matches
CREATE POLICY "matches_select_participant" ON public.matches FOR SELECT USING (
  user_one_id = auth.uid() OR user_two_id = auth.uid() OR public.is_admin()
);
CREATE POLICY "matches_update_participant" ON public.matches FOR UPDATE USING (
  user_one_id = auth.uid() OR user_two_id = auth.uid() OR public.is_admin()
);

-- 8. conversations
CREATE POLICY "conversations_select_member" ON public.conversations FOR SELECT USING (
  public.is_admin() OR EXISTS (
    SELECT 1 FROM public.conversation_members cm
    WHERE cm.conversation_id = id AND cm.user_id = auth.uid()
  )
);

-- 9. conversation_members
CREATE POLICY "conv_members_select_own" ON public.conversation_members FOR SELECT USING (
  user_id = auth.uid() OR public.is_admin() OR EXISTS (
    SELECT 1 FROM public.conversation_members other
    WHERE other.conversation_id = conversation_id AND other.user_id = auth.uid()
  )
);
CREATE POLICY "conv_members_update_own" ON public.conversation_members FOR UPDATE USING (user_id = auth.uid());

-- 10. messages
CREATE POLICY "messages_select_participant" ON public.messages FOR SELECT USING (
  public.is_admin() OR EXISTS (
    SELECT 1 FROM public.conversation_members cm
    WHERE cm.conversation_id = conversation_id AND cm.user_id = auth.uid()
  )
);
CREATE POLICY "messages_insert_participant" ON public.messages FOR INSERT WITH CHECK (
  sender_id = auth.uid() AND EXISTS (
    SELECT 1 FROM public.conversation_members cm
    JOIN public.conversations c ON c.id = cm.conversation_id
    JOIN public.matches m ON m.id = c.match_id
    WHERE cm.conversation_id = conversation_id
      AND cm.user_id = auth.uid()
      AND m.status = 'active'
  )
);
CREATE POLICY "messages_update_own" ON public.messages FOR UPDATE USING (sender_id = auth.uid() OR public.is_admin());

-- 11. message_attachments
CREATE POLICY "attachments_select_participant" ON public.message_attachments FOR SELECT USING (
  public.is_admin() OR EXISTS (
    SELECT 1 FROM public.messages msg
    JOIN public.conversation_members cm ON cm.conversation_id = msg.conversation_id
    WHERE msg.id = message_id AND cm.user_id = auth.uid()
  )
);

-- 12. notifications
CREATE POLICY "notifications_own" ON public.notifications FOR ALL USING (user_id = auth.uid() OR public.is_admin());

-- 13. blocks
CREATE POLICY "blocks_own" ON public.blocks FOR ALL USING (blocker_id = auth.uid() OR public.is_admin());

-- 14. reports
CREATE POLICY "reports_insert_own" ON public.reports FOR INSERT WITH CHECK (reporter_id = auth.uid());
CREATE POLICY "reports_select_own_or_admin" ON public.reports FOR SELECT USING (reporter_id = auth.uid() OR public.is_admin());
CREATE POLICY "reports_admin_update" ON public.reports FOR UPDATE USING (public.is_admin());

-- 15. verification_requests
CREATE POLICY "verif_insert_own" ON public.verification_requests FOR INSERT WITH CHECK (user_id = auth.uid());
CREATE POLICY "verif_select_own_or_admin" ON public.verification_requests FOR SELECT USING (user_id = auth.uid() OR public.is_admin());
CREATE POLICY "verif_admin_update" ON public.verification_requests FOR UPDATE USING (public.is_admin());

-- 16. subscriptions
CREATE POLICY "subs_select_own_or_admin" ON public.subscriptions FOR SELECT USING (user_id = auth.uid() OR public.is_admin());
CREATE POLICY "subs_admin_write" ON public.subscriptions FOR ALL USING (public.is_admin());

-- 17. user_activity
CREATE POLICY "activity_admin_only" ON public.user_activity FOR SELECT USING (public.is_admin());

-- 18. call_sessions
CREATE POLICY "calls_select_participant" ON public.call_sessions FOR SELECT USING (
  caller_id = auth.uid() OR callee_id = auth.uid() OR public.is_admin()
);
CREATE POLICY "calls_insert_caller" ON public.call_sessions FOR INSERT WITH CHECK (caller_id = auth.uid());
CREATE POLICY "calls_update_participant" ON public.call_sessions FOR UPDATE USING (
  caller_id = auth.uid() OR callee_id = auth.uid() OR public.is_admin()
);

-- ----------------------------------------------------------------------------
-- Supabase Storage Buckets & Policies
-- ----------------------------------------------------------------------------
INSERT INTO storage.buckets (id, name, public)
VALUES ('profile-photos', 'profile-photos', TRUE)
ON CONFLICT (id) DO NOTHING;

INSERT INTO storage.buckets (id, name, public)
VALUES ('chat-media', 'chat-media', FALSE)
ON CONFLICT (id) DO NOTHING;

CREATE POLICY "profile_photos_public_read" ON storage.objects
  FOR SELECT USING (bucket_id = 'profile-photos');

CREATE POLICY "profile_photos_user_upload" ON storage.objects
  FOR INSERT WITH CHECK (
    bucket_id = 'profile-photos'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

CREATE POLICY "profile_photos_user_delete" ON storage.objects
  FOR DELETE USING (
    bucket_id = 'profile-photos'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

CREATE POLICY "chat_media_participant_read" ON storage.objects
  FOR SELECT USING (
    bucket_id = 'chat-media'
    AND EXISTS (
      SELECT 1 FROM public.conversation_members cm
      WHERE cm.conversation_id::text = (storage.foldername(name))[1]
        AND cm.user_id = auth.uid()
    )
  );

CREATE POLICY "chat_media_participant_upload" ON storage.objects
  FOR INSERT WITH CHECK (
    bucket_id = 'chat-media'
    AND EXISTS (
      SELECT 1 FROM public.conversation_members cm
      WHERE cm.conversation_id::text = (storage.foldername(name))[1]
        AND cm.user_id = auth.uid()
    )
  );

-- Enable Supabase Realtime for chat, notifications, and calls
ALTER PUBLICATION supabase_realtime ADD TABLE public.messages;
ALTER PUBLICATION supabase_realtime ADD TABLE public.notifications;
ALTER PUBLICATION supabase_realtime ADD TABLE public.call_sessions;
