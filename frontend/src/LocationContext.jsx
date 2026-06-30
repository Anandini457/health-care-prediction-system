import React, { createContext, useState, useContext, useEffect } from 'react';

const LocationContext = createContext();
const API_BASE = "http://127.0.0.1:5000";

export const LocationProvider = ({ children }) => {
  const [locations, setLocations] = useState([]);
  const [currentLocation, setCurrentLocation] = useState('loc_1');

  useEffect(() => {
    fetch(`${API_BASE}/api/locations`)
      .then(res => res.json())
      .then(data => {
        setLocations(data);
        if (data.length > 0) {
          setCurrentLocation(data[0].id);
        }
      })
      .catch(err => console.error("Error fetching locations:", err));
  }, []);

  return (
    <LocationContext.Provider value={{ locations, currentLocation, setCurrentLocation }}>
      {children}
    </LocationContext.Provider>
  );
};

export const useLocation = () => useContext(LocationContext);
