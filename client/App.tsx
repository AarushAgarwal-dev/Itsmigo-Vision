import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, View, TouchableOpacity, SafeAreaView, ActivityIndicator } from 'react-native';
import { Camera, CameraType } from 'expo-camera'; // Check Expo SDK 52 docs if this import changed, usually expo-camera/legacy or similar if deprecated
import { Audio } from 'expo-av';
import { LiveKitRoom, useRoomContext, AudioSession } from '@livekit/react-native';

// MOCK CONSTANTS FOR DEMO (If no keys provided)
const LIVEKIT_URL = "wss://demo.livekit.cloud";
const TOKEN = ""; // User hasn't added this yet

export default function App() {
    const [permission, requestPermission] = Camera.useCameraPermissions();
    const [audioPermission, requestAudioPermission] = Audio.usePermissions();
    const [demoMode, setDemoMode] = useState(true); // Forced True for safety

    useEffect(() => {
        (async () => {
            await requestPermission();
            await requestAudioPermission();
            await AudioSession.startAudioSession();
        })();
    }, []);

    if (!permission?.granted || !audioPermission?.granted) {
        return <View style={styles.container}><Text>Permissions needed. Please grant in settings.</Text></View>;
    }

    // If no token is present, default to "Demo UI Mode" immediately
    if (!TOKEN || demoMode) {
        return <DemoCameraView />;
    }

    return (
        <LiveKitRoom
            serverUrl={LIVEKIT_URL}
            token={TOKEN}
            connect={true}
            options={{ adaptiveStream: true }}
            onError={(err) => {
                console.log("LiveKit Error, switching to Demo Mode", err);
                setDemoMode(true);
            }}
        >
            <MainScreen />
        </LiveKitRoom>
    );
}

// Real LiveKit Screen
function MainScreen() {
    return <DemoCameraView overlayText="Connected to Brain" />;
}

// Visual-Only Demo Screen (No Backend Connection Needed)
function DemoCameraView({ overlayText = "Demo Mode (Offline)" }: { overlayText?: string }) {
    const [type, setType] = useState('back'); // Use string 'back' instead of CameraType.back
    const [scanning, setScanning] = useState(false);
    const [scanResult, setScanResult] = useState("");

    useEffect(() => {
        if (scanning) {
            const timer = setTimeout(() => {
                setScanResult("Mark (Friend) - Happy");
            }, 2000);
            return () => clearTimeout(timer);
        } else {
            setScanResult("");
        }
    }, [scanning]);

    return (
        <View style={styles.container}>
            <Camera style={styles.camera} type={type as any}>
                <SafeAreaView style={styles.overlay}>
                    <View style={styles.header}>
                        <Text style={styles.logo}>Itsmigo Vision</Text>
                        <View style={styles.badge}>
                            <Text style={styles.badgeText}>{overlayText}</Text>
                        </View>
                    </View>

                    <View style={styles.scannerContainer}>
                        {scanning && <View style={styles.reticle} />}
                        {scanResult ? (
                            <View style={styles.resultBox}>
                                <Text style={styles.resultTitle}>FACE DETECTED</Text>
                                <Text style={styles.resultBody}>{scanResult}</Text>
                            </View>
                        ) : null}
                    </View>

                    <TouchableOpacity
                        style={[styles.button, scanning && styles.buttonActive]}
                        onPress={() => setScanning(!scanning)}
                    >
                        <Text style={styles.buttonText}>
                            {scanning ? "Creating Memory..." : "Start Analysis"}
                        </Text>
                        {scanning && <ActivityIndicator color="black" style={{ marginLeft: 10 }} />}
                    </TouchableOpacity>
                </SafeAreaView>
            </Camera>
        </View>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: 'black' },
    camera: { flex: 1 },
    overlay: { flex: 1, justifyContent: 'space-between', padding: 20 },
    header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 10 },
    logo: { color: 'white', fontWeight: '900', fontSize: 20, textShadowColor: 'rgba(0, 0, 0, 0.75)', textShadowOffset: { width: -1, height: 1 }, textShadowRadius: 10 },
    badge: { backgroundColor: 'rgba(255, 255, 255, 0.2)', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 20 },
    badgeText: { color: '#00ff00', fontSize: 12, fontWeight: 'bold' },
    scannerContainer: { flex: 1, justifyContent: 'center', alignItems: 'center' },
    reticle: { width: 250, height: 250, borderColor: '#00ff00', borderWidth: 1, borderRadius: 20, opacity: 0.6, borderStyle: 'dashed' },
    resultBox: { marginTop: 20, backgroundColor: 'rgba(0, 0, 0, 0.8)', padding: 15, borderRadius: 10, borderLeftWidth: 4, borderLeftColor: '#00ff00' },
    resultTitle: { color: '#00ff00', fontSize: 10, fontWeight: '900', letterSpacing: 1, marginBottom: 4 },
    resultBody: { color: 'white', fontSize: 18, fontWeight: 'bold' },
    button: { flexDirection: 'row', backgroundColor: 'white', padding: 20, borderRadius: 30, alignItems: 'center', justifyContent: 'center', marginBottom: 20, shadowColor: "#000", shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.3, shadowRadius: 4.65, elevation: 8 },
    buttonActive: { backgroundColor: '#00ff00' },
    buttonText: { fontSize: 16, fontWeight: 'bold', color: 'black', textTransform: 'uppercase', letterSpacing: 1 }
});
