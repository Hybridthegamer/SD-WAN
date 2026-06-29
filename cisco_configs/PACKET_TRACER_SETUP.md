# Cisco Packet Tracer Setup Guide
## First Rivers Hospital — Hybrid SD-WAN Simulation

---

## Required Devices

| Device | Model | Qty | Purpose |
|--------|-------|-----|---------|
| SD-WAN Edge Router | Cisco 2911 | 1 | Multi-WAN policy routing |
| Core LAN Switch | Cisco 2960 | 1 | VLAN segmentation |
| ISP Routers (simulated) | Cisco 1941 | 3 | MTN, Airtel, SpectraNet gateways |
| End Devices | Generic PC | 8 | One per department per VLAN |
| EHR Server | Generic Server | 1 | Simulated EHR application |

---

## Network Topology

```
  [MTN Gateway]      [Airtel Gateway]    [SpectraNet Gateway]
   10.1.1.2/30        10.2.2.2/30          10.3.3.2/30
        |                   |                    |
   GE0/0 10.1.1.1    GE0/1 10.2.2.1       GE0/2 10.3.3.1
        |                   |                    |
        +-------------------+--------------------+
                            |
                  [SDWAN-EDGE-FRH Router]
                      GE0/3 (trunk)
                            |
                  [CORE-SW-FRH Switch]
          ___________________|___________________
         |           |           |               |
     Fa0/1-4     Fa0/5-8     Fa0/9-12       Fa0/13-16
      VLAN 10     VLAN 20     VLAN 30         VLAN 40
    Reception  Nursing Stn  EHR Records    Admin Office
```

---

## Step-by-Step Setup

### Step 1: Build the topology
1. Open Cisco Packet Tracer 8.2+
2. Drag devices onto the canvas in the layout above
3. Connect devices with the appropriate cable types:
   - Router to Router: **Crossover** or **Serial DCE/DTE**
   - Router to Switch: **Straight-through**
   - Switch to PCs: **Straight-through**
4. Label each device clearly

### Step 2: Configure the SD-WAN Edge Router
1. Click on `SDWAN-EDGE-FRH`
2. Go to the **CLI** tab
3. Paste the contents of `edge_router_config.txt`
4. Type `end` and `write memory`

### Step 3: Configure the Core Switch
1. Click on `CORE-SW-FRH`
2. Go to the **CLI** tab
3. Paste the contents of `core_switch_config.txt`
4. Type `end` and `write memory`

### Step 4: Configure ISP Gateway Routers
For each ISP router, configure the interface facing the SD-WAN router:

**MTN Gateway (10.1.1.2/30):**
```
enable
configure terminal
interface GigabitEthernet0/0
 ip address 10.1.1.2 255.255.255.252
 no shutdown
end
```

**Airtel Gateway (10.2.2.2/30):**
```
enable
configure terminal
interface GigabitEthernet0/0
 ip address 10.2.2.2 255.255.255.252
 no shutdown
end
```

**SpectraNet Gateway (10.3.3.2/30):**
```
enable
configure terminal
interface GigabitEthernet0/0
 ip address 10.3.3.2 255.255.255.252
 no shutdown
end
```

### Step 5: Configure End Devices
Assign static IPs to PCs in each VLAN:

| VLAN | Device | IP | Gateway |
|------|--------|----|---------|
| 10 | Reception-PC1 | 192.168.10.10 | 192.168.10.1 |
| 10 | Reception-PC2 | 192.168.10.11 | 192.168.10.1 |
| 20 | Nursing-PC1   | 192.168.20.10 | 192.168.20.1 |
| 20 | Nursing-PC2   | 192.168.20.11 | 192.168.20.1 |
| 30 | EHR-PC1       | 192.168.30.10 | 192.168.30.1 |
| 30 | EHR-PC2       | 192.168.30.11 | 192.168.30.1 |
| 40 | Admin-PC1     | 192.168.40.10 | 192.168.40.1 |
| 40 | Admin-PC2     | 192.168.40.11 | 192.168.40.1 |

---

## Testing the Configuration

### Verify IP SLA Probes are Running
```
SDWAN-EDGE-FRH# show ip sla statistics
```
All three SLA entries should show **"Number of successes"** incrementing.

### Verify Object Tracking
```
SDWAN-EDGE-FRH# show track
```
All three tracking objects should show **"State: Up"**.

### Verify Policy-Based Routing
```
SDWAN-EDGE-FRH# show ip policy
```
Should show PBR applied on GE0/3.10, GE0/3.20, GE0/3.30, GE0/3.40.

### Test Normal Operation
From `EHR-PC1`, ping the SpectraNet gateway:
```
ping 10.3.3.2
```
Should succeed via the SpectraNet link.

### Test Failover — SpectraNet Failure
1. Shut down the SpectraNet interface on the edge router:
   ```
   SDWAN-EDGE-FRH(config)# interface GigabitEthernet0/2
   SDWAN-EDGE-FRH(config-if)# shutdown
   ```
2. From `EHR-PC1`, ping the EHR server — it should still succeed via MTN/Airtel.
3. Check tracking:
   ```
   SDWAN-EDGE-FRH# show track 3
   ```
   Should now show **"State: Down"**.

### Test Dynamic Path Selection
Enable debug to watch live PBR decisions:
```
SDWAN-EDGE-FRH# debug ip policy
```
Then send traffic from different VLANs and observe which next-hop is chosen.

---

## Chapter 4 Data Collection

After running each scenario, collect these metrics using:
- `show ip sla statistics` → latency measurements
- `show interfaces GigabitEthernetX` → packet counters per link
- `show policy-map interface` → QoS class counters
- `show track` → uptime tracking

Record the values in the Chapter 4 results tables.
