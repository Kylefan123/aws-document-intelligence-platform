export type DocumentStatus = 'pending' | 'processing' | 'completed' | 'failed'

export interface User {
  id: number
  email: string
  full_name: string
  is_active: boolean
  is_admin: boolean
  created_at: string
}

export interface AuthToken {
  access_token: string
  token_type: string
  user: User
}

export interface DocumentListItem {
  id: number
  original_filename: string
  content_type: string
  file_size: number
  status: DocumentStatus
  page_count: number | null
  word_count: number | null
  created_at: string
}

export interface DocumentDetail extends DocumentListItem {
  owner_id: number
  filename: string
  s3_key: string
  error_message: string | null
  extracted_text: string | null
  language: string | null
  summary: string | null
  processed_at: string | null
}

export interface DocumentStats {
  total_documents: number
  pending: number
  processing: number
  completed: number
  failed: number
  total_size_bytes: number
  total_words: number
}
