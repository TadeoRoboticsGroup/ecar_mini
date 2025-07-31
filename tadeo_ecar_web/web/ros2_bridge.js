/**
 * ROS2 Bridge JavaScript - Comunicación con el robot via WebSocket y REST API
 * Adaptación del control HTML original para trabajar con ROS2
 */

class ROS2Bridge {
    constructor() {
        this.websocket = null;
        this.connected = false;
        this.robotState = null;
        this.callbacks = {};
        
        // Configuración
        this.config = {
            websocketUrl: `ws://${window.location.hostname}:8765`,
            apiUrl: `http://${window.location.hostname}:8080/api`,
            reconnectInterval: 3000,
            heartbeatInterval: 30000
        };
        
        // Estado de la aplicación
        this.appState = {
            isConnected: false,
            emergencyStop: false,
            globalSpeed: 50,
            activeMode: 'omnidirectional',
            robotData: {
                battery: 85,
                speed: 0,
                heading: 0,
                imu: { roll: 0, pitch: 0, yaw: 0 },
                encoders: { fl: 0, fr: 0, bl: 0, br: 0 },
                lidar: Array(360).fill(0).map(() => Math.random() * 10)
            },
            wheelPositions: {
                fl: { angle: 0, power: 0 },
                fr: { angle: 0, power: 0 },
                bl: { angle: 0, power: 0 },
                br: { angle: 0, power: 0 }
            },
            joystickPos: { x: 0, y: 0 },
            gearPosition: 0,
            steeringAngle: 0,
            spinAngle: 0,
            differentialAction: ''
        };
        
        this.init();
    }
    
    init() {
        console.log('Inicializando ROS2 Bridge...');
        this.connectWebSocket();
        this.setupEventHandlers();
    }
    
    // WebSocket Connection
    connectWebSocket() {
        try {
            console.log(`Conectando a WebSocket: ${this.config.websocketUrl}`);
            this.websocket = new WebSocket(this.config.websocketUrl);
            
            this.websocket.onopen = () => {
                console.log('WebSocket conectado');
                this.connected = true;
                this.updateConnectionStatus(true);
                this.startHeartbeat();
            };
            
            this.websocket.onmessage = (event) => {
                this.handleWebSocketMessage(event.data);
            };
            
            this.websocket.onclose = () => {
                console.log('WebSocket desconectado');
                this.connected = false;
                this.updateConnectionStatus(false);
                this.scheduleReconnect();
            };
            
            this.websocket.onerror = (error) => {
                console.error('Error en WebSocket:', error);
                this.updateConnectionStatus(false);
            };
            
        } catch (error) {
            console.error('Error al conectar WebSocket:', error);
            this.scheduleReconnect();
        }
    }
    
    scheduleReconnect() {
        setTimeout(() => {
            if (!this.connected) {
                console.log('Intentando reconectar...');
                this.connectWebSocket();
            }
        }, this.config.reconnectInterval);
    }
    
    startHeartbeat() {
        setInterval(() => {
            if (this.connected && this.websocket.readyState === WebSocket.OPEN) {
                this.websocket.send(JSON.stringify({
                    type: 'ping',
                    timestamp: Date.now()
                }));
            }
        }, this.config.heartbeatInterval);
    }
    
    handleWebSocketMessage(data) {
        try {
            const message = JSON.parse(data);
            
            switch (message.type) {
                case 'robot_state':
                    this.updateRobotState(message.data);
                    break;
                case 'pong':
                    // Heartbeat response
                    break;
                default:
                    console.log('Mensaje WebSocket desconocido:', message);
            }
        } catch (error) {
            console.error('Error procesando mensaje WebSocket:', error);
        }
    }
    
    updateRobotState(state) {
        this.robotState = state;
        
        // Actualizar estado de la aplicación
        if (state.battery_level !== undefined) {
            this.appState.robotData.battery = state.battery_level;
        }
        
        if (state.heading !== undefined) {
            this.appState.robotData.heading = state.heading;
        }
        
        if (state.imu) {
            this.appState.robotData.imu = state.imu;
        }
        
        if (state.encoders) {
            this.appState.robotData.encoders = state.encoders;
        }
        
        if (state.lidar_data) {
            this.appState.robotData.lidar = state.lidar_data;
        }
        
        if (state.wheel_positions) {
            this.appState.wheelPositions = state.wheel_positions;
        }
        
        if (state.emergency_stop !== undefined) {
            this.appState.emergencyStop = state.emergency_stop;
        }
        
        // Trigger UI updates
        this.triggerCallback('robot_state_updated', state);
    }
    
    updateConnectionStatus(connected) {
        this.appState.isConnected = connected;
        
        const badge = document.getElementById('connection-badge');
        const wsStatus = document.getElementById('websocket-status');
        
        if (connected) {
            badge.textContent = 'ON';
            badge.className = 'text-[10px] px-1 py-0 bg-green-500 text-white rounded connection-indicator connected';
            wsStatus.textContent = 'Conectado';
        } else {
            badge.textContent = 'OFF';
            badge.className = 'text-[10px] px-1 py-0 bg-red-500 text-white rounded connection-indicator';
            wsStatus.textContent = 'Desconectado';
        }
        
        this.triggerCallback('connection_changed', connected);
    }
    
    // REST API Methods
    async sendCommand(command) {
        try {
            const response = await fetch(`${this.config.apiUrl}/robot/command`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(command)
            });
            
            const result = await response.json();
            
            if (!result.success) {
                console.error('Error en comando:', result.error);
            }
            
            return result;
            
        } catch (error) {
            console.error('Error enviando comando:', error);
            return { success: false, error: error.message };
        }
    }
    
    async getRobotState() {
        try {
            const response = await fetch(`${this.config.apiUrl}/robot/state`);
            const state = await response.json();
            this.updateRobotState(state);
            return state;
        } catch (error) {
            console.error('Error obteniendo estado del robot:', error);
            return null;
        }
    }
    
    // Robot Control Methods
    async sendWheelCommands(wheelData) {
        return await this.sendCommand({
            type: 'wheel_control',
            data: wheelData
        });
    }
    
    async sendEmergencyStop(stopState) {
        const result = await this.sendCommand({
            type: 'emergency_stop',
            data: stopState
        });
        
        if (result.success) {
            this.appState.emergencyStop = stopState;
        }
        
        return result;
    }
    
    async setRobotMode(mode) {
        const result = await this.sendCommand({
            type: 'set_mode',
            data: mode
        });
        
        if (result.success) {
            this.appState.activeMode = mode;
        }
        
        return result;
    }
    
    // Callback system
    on(event, callback) {
        if (!this.callbacks[event]) {
            this.callbacks[event] = [];
        }
        this.callbacks[event].push(callback);
    }
    
    off(event, callback) {
        if (this.callbacks[event]) {
            this.callbacks[event] = this.callbacks[event].filter(cb => cb !== callback);
        }
    }
    
    triggerCallback(event, data) {
        if (this.callbacks[event]) {
            this.callbacks[event].forEach(callback => {
                try {
                    callback(data);
                } catch (error) {
                    console.error(`Error en callback ${event}:`, error);
                }
            });
        }
    }
    
    // Event Handlers Setup
    setupEventHandlers() {
        // Connection button removed for optimization
        
        // Emergency button
        const emergencyBtn = document.getElementById('emergency-btn');
        if (emergencyBtn) {
            emergencyBtn.addEventListener('click', () => {
                this.handleEmergencyStop();
            });
        }
        
        // Global speed slider
        const globalSpeedSlider = document.getElementById('global-speed');
        if (globalSpeedSlider) {
            globalSpeedSlider.addEventListener('input', (e) => {
                this.appState.globalSpeed = parseInt(e.target.value);
                document.getElementById('global-speed-display').textContent = `${this.appState.globalSpeed}%`;
                this.updateWheelPositions();
            });
        }
        
        // Mode buttons
        document.querySelectorAll('.mode-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                if (this.appState.emergencyStop) return;
                
                const mode = btn.dataset.mode;
                this.setRobotMode(mode);
                this.handleModeChange(mode);
            });
        });
        
        // Setup callbacks for UI updates
        this.on('robot_state_updated', (state) => {
            this.updateUI(state);
        });
    }
    
    async handleEmergencyStop() {
        const newState = !this.appState.emergencyStop;
        await this.sendEmergencyStop(newState);
        
        const btn = document.getElementById('emergency-btn');
        const tooltip = document.getElementById('emergency-tooltip');
        const statusElement = document.getElementById('mode-status');
        
        if (newState) {
            btn.className = 'h-16 w-16 bg-red-600 hover:bg-red-700 animate-pulse-red text-white shadow-2xl border-4 border-yellow-400 transition-all duration-200 rounded-full flex items-center justify-center';
            btn.innerHTML = '<i data-lucide="power" class="h-8 w-8"></i>';
            tooltip.textContent = 'Reactivar';
            if (statusElement) statusElement.textContent = 'PARADO';
            
            // Stop all wheels
            this.appState.wheelPositions = {
                fl: { angle: 0, power: 0 },
                fr: { angle: 0, power: 0 },
                bl: { angle: 0, power: 0 },
                br: { angle: 0, power: 0 }
            };
        } else {
            btn.className = 'h-16 w-16 bg-gradient-to-r from-red-500 to-red-600 hover:from-red-600 hover:to-red-700 text-white shadow-2xl border-4 border-yellow-400 transition-all duration-200 rounded-full flex items-center justify-center';
            btn.innerHTML = '<i data-lucide="alert-triangle" class="h-8 w-8"></i>';
            tooltip.textContent = 'Emergencia';
            if (statusElement) statusElement.textContent = 'Activo';
        }
        
        if (typeof lucide !== 'undefined') {
            lucide.createIcons();
        }
    }
    
    handleModeChange(mode) {
        // Update active mode button
        document.querySelectorAll('.mode-btn').forEach(b => {
            b.className = 'mode-btn h-auto p-2 flex flex-col gap-1 transition-all duration-200 border border-gray-300 rounded hover:scale-102';
        });
        
        const activeBtn = document.querySelector(`[data-mode="${mode}"]`);
        if (activeBtn) {
            activeBtn.className = 'mode-btn h-auto p-2 flex flex-col gap-1 transition-all duration-200 bg-gradient-to-br from-blue-600 to-blue-700 text-white shadow-lg scale-105';
        }
        
        // Update mode name
        const modeNames = {
            'omnidirectional': 'Omni',
            'ackerman': 'Ackerman',
            'halo': 'Halo',
            'differential': 'Diferencial',
            'spin': 'Giro',
            'test': 'Test'
        };
        
        const activeModeName = document.getElementById('active-mode-name');
        if (activeModeName) {
            activeModeName.textContent = modeNames[mode] || mode;
        }
        
        // Reset control values
        this.appState.joystickPos = { x: 0, y: 0 };
        this.appState.gearPosition = 0;
        this.appState.steeringAngle = 0;
        this.appState.spinAngle = 0;
        this.appState.differentialAction = '';
        
        this.updateWheelPositions();
    }
    
    updateWheelPositions() {
        if (this.appState.emergencyStop) {
            this.appState.wheelPositions = {
                fl: { angle: 0, power: 0 },
                fr: { angle: 0, power: 0 },
                bl: { angle: 0, power: 0 },
                br: { angle: 0, power: 0 }
            };
        } else {
            // Calculate wheel positions based on active mode
            this.calculateWheelPositions();
        }
        
        // Send commands to robot
        this.sendWheelCommands(this.appState.wheelPositions);
        
        // Update visualization
        this.updateWheelVisualization();
    }
    
    calculateWheelPositions() {
        let wheelPositions = {
            fl: { angle: 0, power: 0 },
            fr: { angle: 0, power: 0 },
            bl: { angle: 0, power: 0 },
            br: { angle: 0, power: 0 }
        };

        switch (this.appState.activeMode) {
            case 'omnidirectional':
                const distance = Math.sqrt(this.appState.joystickPos.x * this.appState.joystickPos.x + this.appState.joystickPos.y * this.appState.joystickPos.y);
                const angle = Math.atan2(this.appState.joystickPos.x, -this.appState.joystickPos.y) * (180 / Math.PI);
                const power = Math.min(1, distance) * this.appState.globalSpeed;

                wheelPositions = {
                    fl: { angle: angle, power: power },
                    fr: { angle: angle, power: power },
                    bl: { angle: angle, power: power },
                    br: { angle: angle, power: power }
                };
                break;

            case 'ackerman':
                const speedFactor = this.getSpeedFactor(this.appState.gearPosition);
                const actualPower = speedFactor * 100;

                wheelPositions = {
                    fl: { angle: this.appState.steeringAngle, power: actualPower },
                    fr: { angle: this.appState.steeringAngle, power: actualPower },
                    bl: { angle: 0, power: actualPower },
                    br: { angle: 0, power: actualPower }
                };
                break;

            case 'halo':
                const haloPower = this.getSpeedFactor(this.appState.gearPosition) * 100;

                wheelPositions = {
                    fl: { angle: this.appState.steeringAngle, power: haloPower },
                    fr: { angle: this.appState.steeringAngle, power: haloPower },
                    bl: { angle: -this.appState.steeringAngle, power: haloPower },
                    br: { angle: -this.appState.steeringAngle, power: haloPower }
                };
                break;

            case 'differential':
                const diffPower = this.getSpeedFactor(this.appState.gearPosition) * 100;

                switch (this.appState.differentialAction) {
                    case 'forward':
                        wheelPositions = {
                            fl: { angle: 0, power: diffPower },
                            fr: { angle: 0, power: diffPower },
                            bl: { angle: 0, power: diffPower },
                            br: { angle: 0, power: diffPower }
                        };
                        break;
                    case 'backward':
                        wheelPositions = {
                            fl: { angle: 0, power: -diffPower },
                            fr: { angle: 0, power: -diffPower },
                            bl: { angle: 0, power: -diffPower },
                            br: { angle: 0, power: -diffPower }
                        };
                        break;
                    case 'left':
                        wheelPositions = {
                            fl: { angle: 0, power: -diffPower },
                            fr: { angle: 0, power: diffPower },
                            bl: { angle: 0, power: -diffPower },
                            br: { angle: 0, power: diffPower }
                        };
                        break;
                    case 'right':
                        wheelPositions = {
                            fl: { angle: 0, power: diffPower },
                            fr: { angle: 0, power: -diffPower },
                            bl: { angle: 0, power: diffPower },
                            br: { angle: 0, power: -diffPower }
                        };
                        break;
                }
                break;

            case 'spin':
                const spinPower = this.getSpeedFactor(this.appState.gearPosition) * 100;

                wheelPositions = {
                    fl: { angle: this.appState.spinAngle, power: spinPower },
                    fr: { angle: this.appState.spinAngle, power: spinPower },
                    bl: { angle: this.appState.spinAngle, power: spinPower },
                    br: { angle: this.appState.spinAngle, power: spinPower }
                };
                break;
        }

        this.appState.wheelPositions = wheelPositions;
    }
    
    getSpeedFactor(gear) {
        if (gear === -1) return -0.5 * (this.appState.globalSpeed / 100); // Reversa
        if (gear === 0) return 0; // Neutro
        return gear * 0.25 * (this.appState.globalSpeed / 100);
    }
    
    updateWheelVisualization() {
        // Wheel visualization removed for optimization
        return;
    }
    
    updateUI(state) {
        // Update battery
        const batteryLevel = document.getElementById('battery-level');
        if (batteryLevel && state.battery_level !== undefined) {
            batteryLevel.textContent = `${state.battery_level.toFixed(0)}%`;
        }
        
        // Update speed
        const speedDisplay = document.getElementById('speed-display');
        if (speedDisplay && state.speed !== undefined) {
            speedDisplay.textContent = state.speed.toFixed(1);
        }
        
        // Update sensor displays
        this.updateSensorDisplay(state);
        this.updateIMUDisplay(state);
        this.updateLidarDisplay(state);
    }
    
    updateSensorDisplay(state) {
        // Simplified sensor display - only battery
        if (state.battery_level !== undefined) {
            const batteryElement = document.getElementById('battery-percentage');
            if (batteryElement) {
                batteryElement.textContent = `${state.battery_level.toFixed(0)}%`;
            }
        }
    }
    
    updateIMUDisplay(state) {
        // IMU display removed for optimization
        return;
    }
    
    updateLidarDisplay(state) {
        // LiDAR display removed for optimization
        return;
    }
}

// Initialize ROS2 Bridge
let ros2Bridge;

document.addEventListener('DOMContentLoaded', function() {
    ros2Bridge = new ROS2Bridge();
    console.log('ROS2 Bridge inicializado');
});