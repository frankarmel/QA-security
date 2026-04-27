"""
Routes pour lancer et gérer les scans de sécurité
"""

from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.db.models import ScanResult, Project, Credential
from app.schemas.scan import (
    ZAPScanCreate, LocustScanCreate, ScanResultResponse,
    ZAPResultResponse, LocustResultResponse, ScanStatusResponse, K6ScanCreate
)
from app.services.zap_service import get_zap_service
from app.services.locust_service import get_locust_service
from app.services.k6_service import get_k6_service
from app.core.security import CredentialEncryption

router = APIRouter()


@router.get("/", summary="Liste tous les scans")
async def list_all_scans(db: AsyncSession = Depends(get_db)):
    """Retourne tous les scans triés par date décroissante"""
    result = await db.execute(
        select(ScanResult).order_by(ScanResult.created_at.desc())
    )
    scans = result.scalars().all()
    return [
        {
            "id": str(s.id),
            "project_id": str(s.project_id),
            "scan_type": s.scan_type,
            "scan_name": s.scan_name,
            "target_url": s.target_url,
            "status": s.status,
            "scan_date": s.scan_date.isoformat() if s.scan_date else None,
            "completed_at": s.completed_at.isoformat() if s.completed_at else None,
            "execution_time_seconds": s.execution_time_seconds,
            "vulnerability_count": s.vulnerability_count or 0,
            "critical_count": s.critical_count or 0,
            "high_count": s.high_count or 0,
            "medium_count": s.medium_count or 0,
            "low_count": s.low_count or 0,
            "load_test_users": s.load_test_users,
            "metrics_json": s.metrics_json or {},
        }
        for s in scans
    ]


@router.post("/zap/start", response_model=ZAPResultResponse, status_code=status.HTTP_201_CREATED)
async def start_zap_scan(
    project_id: UUID,
    scan_data: ZAPScanCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Démarre un scan ZAP (injection SQL, XSS, etc.)
    """
    # Vérifier que le projet existe
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalars().first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Créer l'enregistrement de résultat
    scan = ScanResult(
        project_id=project_id,
        scan_type="zap",
        scan_name=scan_data.scan_name or f"ZAP Scan {datetime.utcnow().isoformat()}",
        target_url=str(scan_data.target_url),
        status="in_progress"
    )
    
    db.add(scan)
    await db.commit()
    await db.refresh(scan)
    
    # Lancer le scan en arrière-plan
    background_tasks.add_task(
        _run_zap_scan_async,
        scan_id=scan.id,
        db=db,
        project_id=project_id,
        target_url=str(scan_data.target_url),
        credential_id=scan_data.credential_id
    )
    
    return ZAPResultResponse(
        id=scan.id,
        project_id=scan.project_id,
        scan_type=scan.scan_type,
        scan_name=scan.scan_name,
        target_url=scan.target_url,
        status=scan.status,
        scan_date=scan.scan_date,
        created_at=scan.created_at,
        vulnerabilities_json=scan.vulnerabilities_json or [],
        vulnerability_count=scan.vulnerability_count or 0,
        critical_count=scan.critical_count or 0,
        high_count=scan.high_count or 0,
        medium_count=scan.medium_count or 0,
        low_count=scan.low_count or 0
    )


@router.post("/locust/start", response_model=LocustResultResponse, status_code=status.HTTP_201_CREATED)
async def start_locust_scan(
    project_id: UUID,
    scan_data: LocustScanCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Démarre un test de charge avec Locust
    """
    # Vérifier que le projet existe
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalars().first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Créer l'enregistrement de résultat
    scan = ScanResult(
        project_id=project_id,
        scan_type="locust",
        scan_name=scan_data.scan_name or f"Load Test {datetime.utcnow().isoformat()}",
        target_url=str(scan_data.target_url),
        status="in_progress",
        load_test_users=scan_data.load_test_users,
        load_test_duration=scan_data.load_test_duration
    )
    
    db.add(scan)
    await db.commit()
    await db.refresh(scan)
    
    # Lancer le test en arrière-plan
    background_tasks.add_task(
        _run_locust_scan_async,
        scan_id=scan.id,
        db=db,
        target_url=str(scan_data.target_url),
        num_users=scan_data.load_test_users,
        spawn_rate=scan_data.load_test_spawn_rate,
        run_time=scan_data.load_test_duration,
        login_email=scan_data.login_email,
        login_password=scan_data.login_password,
    )
    
    return LocustResultResponse(
        id=scan.id,
        project_id=scan.project_id,
        scan_type=scan.scan_type,
        scan_name=scan.scan_name,
        target_url=scan.target_url,
        status=scan.status,
        scan_date=scan.scan_date,
        created_at=scan.created_at,
        load_test_users=scan.load_test_users,
        load_test_duration=scan.load_test_duration,
        metrics_json=scan.metrics_json or {}
    )


@router.post("/k6/start", status_code=status.HTTP_201_CREATED)
async def start_k6_scan(
    project_id: UUID,
    scan_data: K6ScanCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Démarre un test de charge avec K6"""
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalars().first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    scan = ScanResult(
        project_id=project_id,
        scan_type="k6",
        scan_name=scan_data.scan_name or f"K6 Test {__import__('datetime').datetime.utcnow().isoformat()}",
        target_url=str(scan_data.target_url),
        status="in_progress",
        load_test_users=scan_data.load_test_users,
        load_test_duration=scan_data.load_test_duration,
    )
    db.add(scan)
    await db.commit()
    await db.refresh(scan)

    background_tasks.add_task(
        _run_k6_scan_async,
        scan_id=scan.id,
        db=db,
        target_url=str(scan_data.target_url),
        num_users=scan_data.load_test_users,
        run_time=scan_data.load_test_duration,
        login_email=scan_data.login_email,
        login_password=scan_data.login_password,
    )

    return {
        "id": scan.id,
        "project_id": scan.project_id,
        "scan_type": scan.scan_type,
        "scan_name": scan.scan_name,
        "target_url": scan.target_url,
        "status": scan.status,
        "scan_date": scan.scan_date,
        "created_at": scan.created_at,
        "load_test_users": scan.load_test_users,
        "load_test_duration": scan.load_test_duration,
        "metrics_json": {},
    }


@router.get("/{scan_id}/status", response_model=ScanStatusResponse)
async def get_scan_status(
    scan_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Récupère le status d'un scan"""
    result = await db.execute(
        select(ScanResult).where(ScanResult.id == scan_id)
    )
    scan = result.scalars().first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found"
        )
    
    progress = 0
    if scan.status == "completed":
        progress = 100
    elif scan.scan_session:
        progress = scan.scan_session.progress_percent or 0
    
    return ScanStatusResponse(
        scan_id=scan.id,
        status=scan.status,
        progress_percent=progress,
        execution_time_seconds=scan.execution_time_seconds
    )


@router.get("/{scan_id}/results")
async def get_scan_results(
    scan_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Récupère les résultats détaillés d'un scan"""
    result = await db.execute(
        select(ScanResult).where(ScanResult.id == scan_id)
    )
    scan = result.scalars().first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found"
        )
    
    base = {
        "id": scan.id,
        "project_id": scan.project_id,
        "scan_type": scan.scan_type,
        "scan_name": scan.scan_name,
        "target_url": scan.target_url,
        "status": scan.status,
        "scan_date": scan.scan_date,
        "created_at": scan.created_at,
        "completed_at": scan.completed_at,
        "execution_time_seconds": scan.execution_time_seconds,
    }

    if scan.scan_type == "zap":
        return {
            **base,
            "vulnerabilities_json": scan.vulnerabilities_json or [],
            "vulnerability_count": scan.vulnerability_count or 0,
            "critical_count": scan.critical_count or 0,
            "high_count": scan.high_count or 0,
            "medium_count": scan.medium_count or 0,
            "low_count": scan.low_count or 0,
            "zap_scan_id": scan.zap_scan_id,
        }
    else:
        return {
            **base,
            "metrics_json": scan.metrics_json or {},
            "load_test_users": scan.load_test_users,
            "load_test_duration": scan.load_test_duration,
        }


# ============================================
# Background Tasks
# ============================================

async def _run_zap_scan_async(
    scan_id: UUID,
    db: AsyncSession,
    project_id: UUID,
    target_url: str,
    credential_id: UUID = None
):
    """Background task pour exécuter un scan ZAP"""
    try:
        from app.db.models import ScanSession
        import time
        
        zap_service = get_zap_service()
        
        # Vérifier que ZAP est accessible
        is_healthy = await zap_service.is_healthy()
        if not is_healthy:
            await db.execute(
                f"UPDATE scan_results SET status = 'failed', "
                f"error_message = 'ZAP is not accessible at {zap_service.base_url}' "
                f"WHERE id = '{scan_id}'"
            )
            await db.commit()
            return
        
        # Démarrer le scan
        start_time = time.time()
        scan_zap_id = await zap_service.start_scan(target_url)
        
        # Mettre à jour avec l'ID ZAP
        result = await db.execute(
            select(ScanResult).where(ScanResult.id == scan_id)
        )
        scan = result.scalars().first()
        scan.zap_scan_id = scan_zap_id
        await db.commit()
        
        # Attendre la completion
        completed = await zap_service.wait_for_scan_completion(scan_zap_id)
        
        if completed:
            # Récupérer les résultats
            results = await zap_service.get_scan_results(scan_zap_id)
            
            # Mettre à jour la base de données
            scan.status = "completed"
            scan.completed_at = datetime.utcnow()
            scan.execution_time_seconds = int(time.time() - start_time)
            scan.vulnerabilities_json = results['vulnerabilities']
            scan.vulnerability_count = results['total_vulnerabilities']
            scan.critical_count = results['severity_counts'].get('CRITICAL', 0)
            scan.high_count = results['severity_counts'].get('HIGH', 0)
            scan.medium_count = results['severity_counts'].get('MEDIUM', 0)
            scan.low_count = results['severity_counts'].get('LOW', 0)
            
            await db.commit()
    
    except Exception as e:
        print(f"Error running ZAP scan: {str(e)}")
        result = await db.execute(
            select(ScanResult).where(ScanResult.id == scan_id)
        )
        scan = result.scalars().first()
        if scan:
            scan.status = "failed"
            scan.error_message = str(e)
            await db.commit()


async def _run_locust_scan_async(
    scan_id: UUID,
    db: AsyncSession,
    target_url: str,
    num_users: int,
    spawn_rate: int,
    run_time: int,
    login_email: str = None,
    login_password: str = None,
):
    """Background task pour exécuter un test Locust"""
    try:
        import time
        
        locust_service = get_locust_service()
        
        # Démarrer le test
        start_time = time.time()
        results = await locust_service.run_load_test(
            target_url=target_url,
            num_users=num_users,
            spawn_rate=spawn_rate,
            run_time=run_time,
            scenario_name=str(scan_id),
            login_email=login_email,
            login_password=login_password,
        )
        
        # Mettre à jour la base de données
        result = await db.execute(
            select(ScanResult).where(ScanResult.id == scan_id)
        )
        scan = result.scalars().first()
        
        if scan:
            scan.status = "completed"
            scan.completed_at = datetime.utcnow()
            scan.execution_time_seconds = int(time.time() - start_time)
            scan.metrics_json = results
            
            await db.commit()
    
    except Exception as e:
        print(f"Error running Locust scan: {str(e)}")
        result = await db.execute(
            select(ScanResult).where(ScanResult.id == scan_id)
        )
        scan = result.scalars().first()
        if scan:
            scan.status = "failed"
            scan.error_message = str(e)
            await db.commit()
    
    finally:
        locust_service.cleanup()


async def _run_k6_scan_async(
    scan_id: UUID,
    db: AsyncSession,
    target_url: str,
    num_users: int,
    run_time: int,
    login_email: str = None,
    login_password: str = None,
):
    """Background task pour exécuter un test K6"""
    try:
        import time
        from sqlalchemy import select as sa_select

        k6_service = get_k6_service()
        start_time = time.time()

        results = k6_service.run_load_test(
            target_url=target_url,
            num_users=num_users,
            run_time=run_time,
            login_email=login_email,
            login_password=login_password,
            scenario_name=str(scan_id),
        )

        result = await db.execute(sa_select(ScanResult).where(ScanResult.id == scan_id))
        scan = result.scalars().first()
        if scan:
            scan.status = "completed"
            scan.completed_at = __import__('datetime').datetime.utcnow()
            scan.execution_time_seconds = int(time.time() - start_time)
            scan.metrics_json = results
            await db.commit()

    except Exception as e:
        print(f"Error running K6 scan: {str(e)}")
        from sqlalchemy import select as sa_select
        result = await db.execute(sa_select(ScanResult).where(ScanResult.id == scan_id))
        scan = result.scalars().first()
        if scan:
            scan.status = "failed"
            scan.error_message = str(e)
            await db.commit()
