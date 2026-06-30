import React from 'react';
import { AuthProvider } from './AuthContext';
import { LocationProvider } from './LocationContext';
import AppRoutes from './routes';

function App() {
  return (
    <AuthProvider>
      <LocationProvider>
        <AppRoutes />
      </LocationProvider>
    </AuthProvider>
  );
}

export default App;
