import React, { createContext, useContext, useState, ReactNode } from 'react';
import i18n from '../i18n';

interface LanguageContextType {
  currentLanguage: string;
  availableLanguages: Array<{ code: string; name: string; nativeName: string }>;
  changeLanguage: (languageCode: string) => void;
  t: (key: string, options?: any) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};

interface LanguageProviderProps {
  children: ReactNode;
}

export const LanguageProvider: React.FC<LanguageProviderProps> = ({ children }) => {
  const [currentLanguage, setCurrentLanguage] = useState(i18n.language || 'fa');

  const availableLanguages = [
    { code: 'fa', name: 'Persian', nativeName: 'فارسی' },
    { code: 'en', name: 'English', nativeName: 'English' },
  ];

  const changeLanguage = (languageCode: string) => {
    i18n.changeLanguage(languageCode);
    setCurrentLanguage(languageCode);
    
    // Update document direction
    const isRTL = languageCode === 'fa' || languageCode === 'ar';
    document.documentElement.dir = isRTL ? 'rtl' : 'ltr';
    document.documentElement.lang = languageCode;
    
    if (isRTL) {
      document.body.classList.add('rtl');
    } else {
      document.body.classList.remove('rtl');
    }
  };

  const t = (key: string, options?: any) => {
    return i18n.t(key, options);
  };

  const value: LanguageContextType = {
    currentLanguage,
    availableLanguages,
    changeLanguage,
    t,
  };

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
};