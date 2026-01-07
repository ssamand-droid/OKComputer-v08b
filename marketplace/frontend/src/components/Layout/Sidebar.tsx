import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import {
  HomeIcon,
  BriefcaseIcon,
  ChatBubbleLeftRightIcon,
  BellIcon,
  CreditCardIcon,
  UserIcon,
  ShieldCheckIcon,
  ChartBarIcon,
} from '@heroicons/react/24/outline';

const Sidebar: React.FC = () => {
  const { user } = useAuth();

  const navigation = [
    {
      name: 'داشبورد',
      href: '/dashboard',
      icon: HomeIcon,
      roles: ['customer', 'technician'],
    },
    {
      name: 'خدمات',
      href: '/services',
      icon: BriefcaseIcon,
      roles: ['customer', 'technician'],
    },
    {
      name: 'پیام‌ها',
      href: '/messages',
      icon: ChatBubbleLeftRightIcon,
      roles: ['customer', 'technician'],
    },
    {
      name: 'اعلان‌ها',
      href: '/notifications',
      icon: BellIcon,
      roles: ['customer', 'technician'],
    },
    {
      name: 'پرداخت‌ها',
      href: '/payment',
      icon: CreditCardIcon,
      roles: ['customer', 'technician'],
    },
    {
      name: 'پروفایل',
      href: `/profile/${user?.user_type}`,
      icon: UserIcon,
      roles: ['customer', 'technician'],
    },
    {
      name: 'آمار و گزارش‌ها',
      href: '/analytics',
      icon: ChartBarIcon,
      roles: ['technician'],
    },
  ];

  const adminNavigation = [
    {
      name: 'تأیید متخصصین',
      href: '/admin/verification',
      icon: ShieldCheckIcon,
      roles: ['admin'],
    },
  ];

  const userNavigation = user?.user_type === 'admin' 
    ? [...navigation.filter(item => item.roles.includes('customer') || item.roles.includes('technician')), ...adminNavigation]
    : navigation.filter(item => item.roles.includes(user?.user_type || ''));

  return (
    <aside className="w-64 bg-white dark:bg-gray-800 shadow-sm border-r border-gray-200 dark:border-gray-700 min-h-screen">
      <nav className="mt-8 px-4">
        <ul className="space-y-2">
          {userNavigation.map((item) => {
            const Icon = item.icon;
            return (
              <li key={item.name}>
                <NavLink
                  to={item.href}
                  className={({ isActive }) =>
                    `flex items-center space-x-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-blue-50 text-blue-700 dark:bg-blue-900 dark:text-blue-200'
                        : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100 dark:text-gray-400 dark:hover:text-white dark:hover:bg-gray-700'
                    }`
                  }
                >
                  <Icon className="w-5 h-5" />
                  <span>{item.name}</span>
                </NavLink>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* User Info */}
      {user && (
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200 dark:border-gray-700">
          <div className="flex items-center space-x-3">
            {user.avatar ? (
              <img
                src={user.avatar}
                alt={user.first_name}
                className="w-8 h-8 rounded-full"
              />
            ) : (
              <div className="w-8 h-8 bg-gray-300 dark:bg-gray-600 rounded-full flex items-center justify-center">
                <span className="text-sm font-medium text-gray-600 dark:text-gray-300">
                  {user.first_name?.[0]}{user.last_name?.[0]}
                </span>
              </div>
            )}
            <div>
              <p className="text-sm font-medium text-gray-900 dark:text-white">
                {user.first_name} {user.last_name}
              </p>
              <p className="text-xs text-gray-500 dark:text-gray-400">
                {user.user_type === 'customer' ? 'مشتری' : 'متخصص'}
              </p>
            </div>
          </div>
        </div>
      )}
    </aside>
  );
};

export default Sidebar;