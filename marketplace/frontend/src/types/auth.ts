export interface User {
  id: string;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  user_type: 'customer' | 'technician';
  is_verified: boolean;
  avatar?: string;
  date_joined: string;
  profile?: CustomerProfile | TechnicianProfile;
}

export interface CustomerProfile {
  company_name?: string;
  registration_number?: string;
  address?: string;
  is_company_approved: boolean;
}

export interface TechnicianProfile {
  bio?: string;
  experience_years: number;
  hourly_rate: number;
  verification_status: 'pending' | 'approved' | 'rejected';
  rating: number;
  total_reviews: number;
  successful_services: number;
  skills: TechnicianSkill[];
}

export interface TechnicianSkill {
  skill: Skill;
  proficiency_level: number;
  years_experience: number;
  certified: boolean;
}

export interface Skill {
  id: string;
  name: string;
  description: string;
  category: string;
}

export interface LoginResponse {
  access: string;
  refresh: string;
  user: User;
}

export interface RegisterResponse {
  access: string;
  refresh: string;
  user: User;
}

export interface RefreshTokenResponse {
  access: string;
}